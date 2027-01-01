"""Lifecycle helpers linking prospective snapshots to later observed outcomes.

Nothing here produces estimates, authenticates publication time or authorizes
prediction. It enforces ordering, verifies game completion, preserves outcome
content in append-only versioned storage, detects source corrections without
discarding conflicting rows, and selects snapshot/outcome pairs that are
eligible for later independent evaluation.
"""

import hashlib
import io
import json
import os
import re
from datetime import timedelta
from pathlib import Path

import pandas as pd

from historical_completion_evidence import parse_aware_utc
from prospective_evidence_policy import CUTOFF_MINUTES

EVIDENCE_TIER = "prospective_candidate_unauthenticated"

COMPLETED = "completed"

STATUS_ALIASES = {
    "scheduled": "scheduled",
    "pre": "scheduled",
    "upcoming": "scheduled",
    "in_progress": "in_progress",
    "inprogress": "in_progress",
    "live": "in_progress",
    "suspended": "suspended",
    "postponed": "postponed",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "completed": COMPLETED,
    "complete": COMPLETED,
    "final": COMPLETED,
    "closed": COMPLETED,
}

IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,128}$")

RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def classify_observation(retrieved_at_utc, kickoff_utc):
    retrieved = parse_aware_utc(retrieved_at_utc)
    kickoff = parse_aware_utc(kickoff_utc)

    if retrieved is None or kickoff is None:
        raise ValueError("Timezone-aware timestamps required")

    if retrieved <= kickoff - timedelta(minutes=CUTOFF_MINUTES):
        return "pre_event"

    if retrieved < kickoff:
        return "within_cutoff_window"

    return "post_event"


def verify_game_completion(game, observed_at_utc):
    """Classify game state from explicit status and score evidence.

    ``game`` has ``kickoff_utc``, ``status``, ``home_score`` and
    ``away_score``. A game is final only with an explicit completed status
    and both scores. Elapsed time never establishes completion, and scores
    without a final status are treated as in progress.
    """

    kickoff = parse_aware_utc(game.get("kickoff_utc"))
    observed = parse_aware_utc(observed_at_utc)

    if kickoff is None or observed is None:
        raise ValueError("Timezone-aware kickoff and observation required")

    scores_present = not (
        pd.isna(game.get("home_score")) or pd.isna(game.get("away_score"))
    )
    raw_status = game.get("status")

    if raw_status is None or pd.isna(raw_status):
        if observed < kickoff:
            return {
                "status": "scheduled",
                "final": False,
                "evidence_type": "kickoff_not_reached",
                "reasons": [],
            }

        return {
            "status": "in_progress",
            "final": False,
            "evidence_type": "no_explicit_final_status",
            "reasons": ["explicit_final_status_required"],
        }

    status = STATUS_ALIASES.get(
        str(raw_status).strip().lower().replace(" ", "_")
    )

    if status is None:
        return {
            "status": "unknown",
            "final": False,
            "evidence_type": "unrecognized_status",
            "reasons": [f"unrecognized_status:{raw_status}"],
        }

    reasons = []

    if status == COMPLETED and not scores_present:
        status = "in_progress"
        reasons.append("completed_status_without_scores")
    elif status == COMPLETED and observed < kickoff:
        status = "unknown"
        reasons.append("completed_status_before_kickoff")

    return {
        "status": status,
        "final": status == COMPLETED,
        "evidence_type": "explicit_status",
        "reasons": reasons,
    }


def _normalize_frame(content, label):
    try:
        return pd.read_csv(io.BytesIO(content), dtype=str, keep_default_na=False)
    except (ValueError, pd.errors.ParserError) as error:
        raise ValueError(f"{label} content is not readable CSV: {error}")


def detect_source_correction(old_content, new_content, key_columns):
    """Row-level comparison of two versions of one source file.

    Duplicate keys are never dropped: each key is compared as a sorted
    multiset of rows, and duplicated or conflicting keys are reported.
    Rows with a null key value are compared as their own group and counted.
    """

    key = list(key_columns)

    if not key:
        raise ValueError("At least one key column is required")

    old = _normalize_frame(old_content, "old")
    new = _normalize_frame(new_content, "new")
    missing = {
        "old": [c for c in key if c not in old.columns],
        "new": [c for c in key if c not in new.columns],
    }

    if missing["old"] or missing["new"]:
        raise ValueError(f"Missing key columns: {missing}")

    columns_added = [c for c in new.columns if c not in old.columns]
    columns_removed = [c for c in old.columns if c not in new.columns]
    shared = [c for c in old.columns if c in new.columns]

    def groups(frame):
        grouped = {}

        for row in frame[shared].itertuples(index=False, name=None):
            lookup = dict(zip(shared, row))
            identity = tuple(lookup[c] for c in key)
            grouped.setdefault(identity, []).append(row)

        return {k: sorted(v) for k, v in grouped.items()}

    old_groups = groups(old)
    new_groups = groups(new)
    old_keys = set(old_groups)
    new_keys = set(new_groups)
    changed = [
        k for k in old_keys & new_keys if old_groups[k] != new_groups[k]
    ]

    def duplicates(grouped):
        return [k for k, v in grouped.items() if len(v) > 1]

    def conflicting(grouped):
        return [k for k, v in grouped.items() if len(set(v)) > 1]

    def null_keys(grouped):
        return [k for k in grouped if any(part == "" for part in k)]

    same_content = (
        not columns_added
        and not columns_removed
        and not (old_keys ^ new_keys)
        and not changed
    )

    return {
        "identical_bytes": old_content == new_content,
        "identical_content": same_content,
        "reordered_only": bool(
            same_content
            and old_content != new_content
            and list(old.columns) == list(new.columns)
        ),
        "columns_added": columns_added,
        "columns_removed": columns_removed,
        "added_keys": len(new_keys - old_keys),
        "removed_keys": len(old_keys - new_keys),
        "changed_keys": len(changed),
        "duplicate_keys_old": len(duplicates(old_groups)),
        "duplicate_keys_new": len(duplicates(new_groups)),
        "conflicting_duplicate_keys_old": len(conflicting(old_groups)),
        "conflicting_duplicate_keys_new": len(conflicting(new_groups)),
        "null_key_groups_old": len(null_keys(old_groups)),
        "null_key_groups_new": len(null_keys(new_groups)),
        "old_rows": len(old),
        "new_rows": len(new),
    }


class OutcomeEvidenceStore:
    """Append-only, versioned storage of observed game outcomes.

    Layout: ``root/<source_id>/<dataset_id>/<game_id>/<sequence>.bin`` and a
    matching ``.json`` manifest. Files are created exclusively and never
    modified. Identity is (source_id, dataset_id, game_id): observations of
    different sources or datasets never supersede each other.
    """

    def __init__(self, root):
        self.root = Path(root)

    def _directory(self, source_id, dataset_id, game_id):
        for part in (source_id, dataset_id, game_id):
            if not isinstance(part, str) or not IDENTIFIER_PATTERN.match(part):
                raise ValueError(f"Invalid identifier: {part!r}")

            if (
                part.startswith(".")
                or part.endswith(".")
                or part.split(".")[0].upper() in RESERVED_NAMES
            ):
                raise ValueError(f"Reserved or unsafe identifier: {part!r}")

        return self.root / source_id / dataset_id / game_id

    def _scan(self, source_id, dataset_id, game_id):
        """Return committed manifests and any storage problems.

        A manifest is the commit marker: content is written first and the
        manifest last, so content without a manifest is an interrupted write.
        """

        directory = self._directory(source_id, dataset_id, game_id)
        entries, problems = [], []

        if not directory.exists():
            return entries, problems

        manifests = {}

        for path in sorted(directory.glob("*.json")):
            try:
                manifests[path.stem] = json.loads(
                    path.read_text(encoding="utf-8")
                )
            except (OSError, ValueError):
                problems.append(f"unreadable_manifest:{path.name}")

        for path in sorted(directory.iterdir()):
            if path.suffix == ".tmp":
                problems.append(f"incomplete_write:{path.name}")
            elif path.suffix == ".bin" and path.stem not in manifests:
                problems.append(f"orphaned_content:{path.name}")

        for stem, manifest in manifests.items():
            required = ("sequence", "content_sha256", "content_bytes",
                        "observed_at_utc", "kickoff_utc", "game_id")

            if not isinstance(manifest, dict) or any(
                k not in manifest for k in required
            ):
                problems.append(f"incomplete_manifest:{stem}.json")
            else:
                entries.append(manifest)

        return entries, problems

    def history(self, source_id, dataset_id, game_id):
        entries, problems = self._scan(source_id, dataset_id, game_id)

        if problems:
            raise ValueError(f"Outcome storage is not intact: {problems}")

        return entries

    def latest(self, source_id, dataset_id, game_id):
        history = self.history(source_id, dataset_id, game_id)

        return history[-1] if history else None

    def version_as_of(self, source_id, dataset_id, game_id, as_of_utc):
        """The outcome version that was current at ``as_of_utc``."""

        cutoff = parse_aware_utc(as_of_utc)

        if cutoff is None:
            raise ValueError("Timezone-aware time required")

        current = None

        for entry in self.history(source_id, dataset_id, game_id):
            if parse_aware_utc(entry["observed_at_utc"]) <= cutoff:
                current = entry

        return current

    @staticmethod
    def _write_exclusive(path, data):
        """Write via a temporary file and publish without overwriting."""

        temporary = path.with_name(path.name + ".tmp")

        with temporary.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())

        try:
            os.link(temporary, path)
        finally:
            temporary.unlink()

    def record(
        self,
        *,
        game_id,
        source_id,
        dataset_id,
        source_version,
        observed_at_utc,
        content,
        game,
    ):
        """Record a final outcome observation or a later correction."""

        if not isinstance(content, bytes) or not content:
            raise ValueError("Nonempty bytes required")

        if not isinstance(source_version, str) or not source_version.strip():
            raise ValueError("Source version required")

        observed = parse_aware_utc(observed_at_utc)

        if observed is None:
            raise ValueError("Timezone-aware observation time required")

        if game.get("game_id") != game_id:
            raise ValueError(
                "Game metadata does not correspond to the supplied game_id"
            )

        completion = verify_game_completion(game, observed_at_utc)

        if not completion["final"]:
            raise ValueError(
                f"Game outcome is not final ({completion['status']}): "
                f"{completion['reasons'] or completion['evidence_type']}"
            )

        directory = self._directory(source_id, dataset_id, game_id)
        history = self.history(source_id, dataset_id, game_id)
        digest = hashlib.sha256(content).hexdigest()

        if history:
            previous = history[-1]

            if previous["content_sha256"] == digest:
                return {**previous, "status": "already_recorded"}

            if observed < parse_aware_utc(previous["observed_at_utc"]):
                raise ValueError("Correction observed before the prior version")

        sequence = len(history) + 1
        directory.mkdir(parents=True, exist_ok=True)
        stem = f"{sequence:04d}"
        manifest = {
            "game_id": game_id,
            "source_id": source_id,
            "dataset_id": dataset_id,
            "source_version": source_version,
            "kickoff_utc": game["kickoff_utc"],
            "observed_at_utc": observed_at_utc,
            "content_sha256": digest,
            "content_bytes": len(content),
            "content_file": f"{stem}.bin",
            "completion_evidence": completion,
            "sequence": sequence,
            "previous_content_sha256": (
                history[-1]["content_sha256"] if history else None
            ),
            "evidence_tier": EVIDENCE_TIER,
            "publication_time_authenticated": False,
        }

        self._write_exclusive(directory / f"{stem}.bin", content)
        self._write_exclusive(
            directory / f"{stem}.json",
            json.dumps(manifest, sort_keys=True, indent=2).encode("utf-8"),
        )

        return {
            **manifest,
            "status": "recorded" if not history else "correction_recorded",
        }

    def recover(self, source_id, dataset_id, game_id):
        """Remove unpublished temporary files; report what remains.

        Published content without a manifest is never deleted or adopted;
        it stays reported as an orphan for manual review.
        """

        directory = self._directory(source_id, dataset_id, game_id)

        if directory.exists():
            for path in directory.glob("*.tmp"):
                path.unlink()

        return self._scan(source_id, dataset_id, game_id)[1]

    def load_content(self, source_id, dataset_id, game_id, sequence):
        directory = self._directory(source_id, dataset_id, game_id)

        return (directory / f"{sequence:04d}.bin").read_bytes()

    def verify(self, source_id, dataset_id, game_id):
        """Re-hash preserved content and check the correction chain."""

        history, problems = self._scan(source_id, dataset_id, game_id)
        previous = None

        for expected, entry in enumerate(history, start=1):
            if entry["sequence"] != expected:
                problems.append(f"sequence_gap_at_{expected}")

            if entry.get("previous_content_sha256") != previous:
                problems.append(f"broken_chain_at_{expected}")

            try:
                content = self.load_content(
                    source_id, dataset_id, game_id, entry["sequence"]
                )
            except OSError:
                problems.append(f"content_missing_at_{expected}")
                content = None

            if content is not None:
                if hashlib.sha256(content).hexdigest() != entry["content_sha256"]:
                    problems.append(f"fingerprint_mismatch_at_{expected}")

                if len(content) != entry["content_bytes"]:
                    problems.append(f"size_mismatch_at_{expected}")

            previous = entry["content_sha256"]

        return {"versions": len(history), "valid": not problems, "problems": problems}

    def latest_for_game(self, game_id):
        """Latest verified observation per (source, dataset) for one game.

        Stores that fail verification are excluded, never partially used.
        """

        found = []

        if not self.root.exists():
            return found

        for source in sorted(p for p in self.root.iterdir() if p.is_dir()):
            for dataset in sorted(p for p in source.iterdir() if p.is_dir()):
                try:
                    if not (source / dataset.name / game_id).exists():
                        continue

                    if not self.verify(source.name, dataset.name, game_id)["valid"]:
                        continue

                    latest = self.latest(source.name, dataset.name, game_id)
                except ValueError:
                    continue

                if latest is not None:
                    found.append(latest)

        return found


def build_evaluation_pairs(store, outcome_store):
    """Pair each final outcome with pre-event candidate snapshots."""

    pairs = []

    for manifest in store.list_manifests():
        metadata = manifest["metadata"]

        if manifest["validation_classification"] != "prospective_candidate":
            continue

        for game_id in manifest["applicable_game_ids"]:
            for outcome in outcome_store.latest_for_game(game_id):
                if classify_observation(
                    metadata["retrieved_at_utc"], outcome["kickoff_utc"]
                ) != "pre_event":
                    continue

                pairs.append({
                    "game_id": game_id,
                    "dataset_id": metadata["dataset_id"],
                    "snapshot_id": manifest["snapshot_id"],
                    "snapshot_version": manifest["snapshot_version"],
                    "outcome_source_id": outcome["source_id"],
                    "outcome_dataset_id": outcome["dataset_id"],
                    "outcome_content_sha256": outcome["content_sha256"],
                    "outcome_sequence": outcome["sequence"],
                    "evidence_tier": EVIDENCE_TIER,
                })

    return pairs
