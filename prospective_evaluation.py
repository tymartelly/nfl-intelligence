"""Evaluation of sealed prospective estimates against later outcomes.

This module only scores records that are supplied to it. It does not generate
estimates. A record is eligible for independent calibration only when its
input evidence is authenticated, the estimate was sealed before the cutoff,
its provenance (artifact, outcome version) is verifiable, and the observation
was not previously examined. Historical fixtures are never eligible.
"""

import math
import re

import pandas as pd

from historical_completion_evidence import parse_aware_utc

VERSION = "2.0.0"

NOMINAL_COVERAGE = 0.80
ACCEPTANCE_BAND = (0.75, 0.85)

# Sample adequacy. For a nominal 80% interval the standard error of the
# observed coverage is sqrt(0.8 * 0.2 / n). Requiring the 95% half-width
# (1.96 * SE) to fit inside the +/-5 point acceptance band needs
# n >= (1.96 / 0.05) ** 2 * 0.16 = 245.9, so 246 is the least that could
# demonstrate coverage inside the band; 250 is used. Observations share games
# and players, so raw counts overstate independent information: a minimum
# number of distinct games and players is also required. These are minimum
# conditions, not proof of reliability.
MINIMUM_ELIGIBLE_RECORDS = 250
MINIMUM_DISTINCT_GAMES = 30
MINIMUM_DISTINCT_PLAYERS = 30
MAXIMUM_MISSING_FRACTION = 0.05

IDENTITY_FIELDS = (
    "player_id",
    "game_id",
    "target",
    "model_id",
    "model_artifact_sha256",
)

RECORD_FIELDS = IDENTITY_FIELDS + (
    "position",
    "training_cutoff",
    "input_evidence_class",
    "outcome_source_id",
    "outcome_dataset_id",
    "outcome_sequence",
    "outcome_content_sha256",
    "sealed_at_utc",
    "information_cutoff_utc",
    "point_estimate",
    "lower",
    "upper",
    "observed",
    "baseline_estimate",
    "previously_examined",
)

AUTHENTICATED_CLASS = "authenticated_prospective_observation"

SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _missing(value):
    return value is None or (not isinstance(value, bool) and pd.isna(value))


def eligibility_reasons(
    record, outcome_store=None, known_artifacts=None
):
    """Reasons a record cannot count as independent prospective evidence."""

    reasons = [
        f"missing_{field}"
        for field in RECORD_FIELDS
        if _missing(record.get(field))
    ]

    if reasons:
        return reasons

    if record["input_evidence_class"] != AUTHENTICATED_CLASS:
        reasons.append("input_evidence_not_authenticated")

    sealed = parse_aware_utc(record["sealed_at_utc"])
    cutoff = parse_aware_utc(record["information_cutoff_utc"])

    if sealed is None or cutoff is None:
        reasons.append("invalid_timestamps")
    elif sealed > cutoff:
        reasons.append("estimate_sealed_after_cutoff")

    if record["previously_examined"] is not False:
        reasons.append("observation_previously_examined")

    if not record["lower"] <= record["point_estimate"] <= record["upper"]:
        reasons.append("interval_does_not_contain_estimate")

    if not SHA256.match(str(record["model_artifact_sha256"])):
        reasons.append("invalid_artifact_fingerprint")
    elif known_artifacts is not None and known_artifacts.get(
        record["model_id"]
    ) != record["model_artifact_sha256"]:
        reasons.append("artifact_fingerprint_mismatch")

    if not SHA256.match(str(record["outcome_content_sha256"])):
        reasons.append("invalid_outcome_fingerprint")
    elif outcome_store is None:
        reasons.append("outcome_provenance_unverified")
    else:
        try:
            history = outcome_store.history(
                record["outcome_source_id"],
                record["outcome_dataset_id"],
                record["game_id"],
            )
        except ValueError:
            history = None
            reasons.append("outcome_store_not_intact")

        if history is not None:
            match = [
                e for e in history
                if e["sequence"] == record["outcome_sequence"]
                and e["content_sha256"] == record["outcome_content_sha256"]
            ]

            if not match:
                reasons.append("outcome_version_not_found")

    return reasons


def _identity(record):
    return tuple(record.get(f) for f in IDENTITY_FIELDS)


def deduplicate(records):
    """Collapse exact duplicates; exclude identities with conflicting copies.

    Returns (unique_records, duplicates_removed, conflicting_identities).
    """

    seen = {}

    for record in records:
        seen.setdefault(_identity(record), []).append(record)

    unique, removed, conflicts = [], 0, 0

    for copies in seen.values():
        distinct = {repr(sorted(c.items(), key=lambda kv: kv[0])) for c in copies}
        removed += len(copies) - len(distinct)

        if len(distinct) > 1:
            conflicts += 1
        else:
            unique.append(copies[0])

    return unique, removed, conflicts


def evaluate_records(records, outcome_store=None, known_artifacts=None):
    """Metrics and classifications per (target, model, artifact)."""

    records = list(records)
    unique, removed, conflicts = deduplicate(records)
    frame = pd.DataFrame(unique)
    result = {
        "records_supplied": len(records),
        "unique_identities": len(unique),
        "duplicates_removed": removed,
        "conflicting_identities_excluded": conflicts,
        "models": {},
        "evaluation_version": VERSION,
    }

    if frame.empty:
        result.update(
            eligible_records=0,
            independent_calibration_established=False,
        )
        return result

    reasons = [
        eligibility_reasons(r, outcome_store, known_artifacts)
        for r in frame.to_dict("records")
    ]
    frame["eligible"] = [not r for r in reasons]
    frame["missing_field"] = [
        any(x.startswith("missing_") for x in r) for r in reasons
    ]
    result["eligible_records"] = int(frame["eligible"].sum())
    result["ineligible_reasons"] = (
        pd.Series([x for r in reasons for x in r]).value_counts().to_dict()
        if any(reasons)
        else {}
    )
    all_accepted = True

    for (target, model, sha), group in frame.groupby(
        ["target", "model_id", "model_artifact_sha256"], dropna=False
    ):
        eligible = group[group["eligible"]]
        n = len(eligible)
        games = int(eligible["game_id"].nunique()) if n else 0
        players = int(eligible["player_id"].nunique()) if n else 0
        entry = {
            "n_total": len(group),
            "n_eligible": n,
            "distinct_games": games,
            "distinct_players": players,
            "missing_fraction": float(group["missing_field"].mean()),
        }

        if n:
            error = eligible["observed"] - eligible["point_estimate"]
            baseline = eligible["observed"] - eligible["baseline_estimate"]
            inside = (
                (eligible["observed"] >= eligible["lower"])
                & (eligible["observed"] <= eligible["upper"])
            )
            entry.update(
                mae=float(error.abs().mean()),
                rmse=float(math.sqrt((error ** 2).mean())),
                signed_error=float(error.mean()),
                baseline_mae=float(baseline.abs().mean()),
                coverage=float(inside.mean()),
                mean_width=float((eligible["upper"] - eligible["lower"]).mean()),
            )
            entry["beats_baseline"] = entry["mae"] < entry["baseline_mae"]

        entry["sample_adequate"] = (
            n >= MINIMUM_ELIGIBLE_RECORDS
            and games >= MINIMUM_DISTINCT_GAMES
            and players >= MINIMUM_DISTINCT_PLAYERS
            and entry["missing_fraction"] <= MAXIMUM_MISSING_FRACTION
        )

        if n == 0:
            classification = "no_eligible_records"
        elif not entry["sample_adequate"]:
            classification = "insufficient_sample"
        elif not (
            ACCEPTANCE_BAND[0] <= entry["coverage"] <= ACCEPTANCE_BAND[1]
        ):
            classification = "coverage_outside_acceptance_band"
        else:
            classification = "calibration_accepted"

        entry["calibration_classification"] = classification
        all_accepted = all_accepted and classification == "calibration_accepted"
        result["models"][f"{target}|{model}|{sha}"] = entry

    result["independent_calibration_established"] = bool(all_accepted)
    result["minimum_eligible_records"] = MINIMUM_ELIGIBLE_RECORDS
    result["acceptance_band"] = ACCEPTANCE_BAND

    return result
