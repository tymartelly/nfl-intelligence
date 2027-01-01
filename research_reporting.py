"""Reusable exports for descriptive historical research records."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd


def frame_records(frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Convert a dataframe to JSON-safe records with nulls preserved."""

    return json.loads(frame.to_json(orient="records", date_format="iso"))


def historical_research_json(
    *,
    dataset: str,
    season: int,
    source: str,
    retrieval_timestamp: str | None,
    latest_included_week: int | None,
    records: pd.DataFrame,
    summary: pd.DataFrame | None = None,
    missing_fields: list[str] | None = None,
) -> str:
    """Serialize a traceable historical report without filling missing fields."""

    payload: dict[str, Any] = {
        "report_type": "descriptive_historical_research",
        "dataset": dataset,
        "season": season,
        "latest_included_week": latest_included_week,
        "source": source,
        "retrieval_timestamp": retrieval_timestamp,
        "missing_fields": missing_fields or [],
        "summary": frame_records(summary) if summary is not None else [],
        "records": frame_records(records),
    }
    return json.dumps(payload, indent=2, allow_nan=False)
