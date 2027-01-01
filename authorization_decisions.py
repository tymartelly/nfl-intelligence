"""Explicit, human-recorded authorization decisions.

A decision is a JSON file named ``<scope>.json`` in the decisions directory.
Nothing in the repository creates these files; their absence means the scope
is not authorized (fail closed). A decision never replaces the evidence
prerequisites checked by ``operational_authorization_assessment``.
"""

import json
from pathlib import Path

import pandas as pd

VERSION = "1.0.0"

ROOT = Path(__file__).resolve().parents[0]
DEFAULT_DIRECTORY = ROOT / "authorization_decisions"

SCOPES = (
    "prospective_acquisition",
    "permanent_storage",
    "model_training",
    "prospective_shadow_estimation",
    "experimental_statistical_projection",
    "operational_prediction",
)

REQUIRED_FIELDS = (
    "decision_id",
    "scope",
    "decision",
    "decided_by",
    "decided_at_utc",
    "rationale",
)


def load_decision(scope, directory=DEFAULT_DIRECTORY, now=None):
    """Return a validated granted decision, or None with a reason."""

    if scope not in SCOPES:
        raise ValueError(f"Unknown authorization scope: {scope}")

    path = Path(directory) / f"{scope}.json"

    if not path.exists():
        return {"granted": False, "reason": "no_decision_recorded"}

    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"granted": False, "reason": "decision_unreadable"}

    if not isinstance(record, dict):
        return {"granted": False, "reason": "decision_malformed"}

    for field in REQUIRED_FIELDS:
        value = record.get(field)

        if not isinstance(value, str) or not value.strip():
            return {"granted": False, "reason": f"decision_missing_{field}"}

    references = record.get("evidence_references")

    if (
        not isinstance(references, list)
        or not references
        or any(not isinstance(r, str) or not r.strip() for r in references)
    ):
        return {"granted": False, "reason": "decision_missing_evidence_references"}

    if record["scope"] != scope:
        return {"granted": False, "reason": "decision_scope_mismatch"}

    if record.get("revoked") is True:
        return {"granted": False, "reason": "decision_revoked"}

    decided = pd.to_datetime(record["decided_at_utc"], utc=True, errors="coerce")

    if pd.isna(decided):
        return {"granted": False, "reason": "decision_invalid_timestamp"}

    current = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")

    if decided > current:
        return {"granted": False, "reason": "decision_dated_in_future"}

    expires = record.get("expires_at_utc")

    if expires is not None:
        expiry = pd.to_datetime(expires, utc=True, errors="coerce")

        if pd.isna(expiry):
            return {"granted": False, "reason": "decision_invalid_expiry"}

        if expiry <= current:
            return {"granted": False, "reason": "decision_expired"}

    if record["decision"] != "granted":
        return {"granted": False, "reason": "decision_not_granted"}

    return {"granted": True, "reason": "decision_recorded", "record": record}
