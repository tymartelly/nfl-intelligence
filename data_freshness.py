from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import json

import requests

from database import get_connection, initialize_database
from database import get_read_connection


AUTOMATION_STATUS_URL = (
    "https://github.com/nflverse/nflverse-data/actions"
)
AUTOMATION_API_URL = (
    "https://api.github.com/repos/nflverse/"
    "nflverse-data/actions/runs"
)
RELEASE_API_URL = (
    "https://api.github.com/repos/nflverse/"
    "nflverse-data/releases/tags"
)

DATASETS = {
    "schedules": "schedules",
    "team_stats": "stats_team",
    "player_stats": "stats_player",
    "rosters": "rosters",
    "play_by_play": "pbp",
    "snap_counts": "snap_counts",
}

FRESHNESS_CRITERIA = {
    "current": "Provider update is no more than 72 hours old and the latest workflow run succeeded.",
    "delayed": "Workflow did not succeed or provider update is older than 72 hours.",
    "stale": "Provider or retrieval data is older than 7 days.",
    "unavailable": "The source could not be contacted or returned no usable metadata.",
    "unverified": "A retrieval occurred, but provider/workflow metadata is missing.",
}
_UNSET = object()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_provider_timestamp(value):
    if not value:
        return None

    text = str(value).strip()
    for zone_name in ("EST", "EDT"):
        if text.upper().endswith(zone_name):
            zone = ZoneInfo("America/New_York")
            cleaned = text[: -len(zone_name)].strip()
            parsed = datetime.strptime(cleaned, "%Y-%m-%d %H:%M:%S")
            return parsed.replace(tzinfo=zone).astimezone(timezone.utc)

    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def fetch_nflverse_workflow_status(
    session=None,
    timeout=15,
) -> dict:
    http = session or requests
    try:
        response = http.get(
            AUTOMATION_API_URL,
            params={"per_page": 20},
            timeout=timeout,
        )
        response.raise_for_status()
        runs = response.json().get("workflow_runs", [])
        relevant = [
            run for run in runs
            if run.get("name") in {
                "archive_nflversedata",
                "archive_s3",
            }
        ]
        if not relevant:
            return {
                "status": "unverified",
                "conclusion": None,
                "run_name": None,
                "updated_at": None,
                "page_url": AUTOMATION_STATUS_URL,
            }

        latest = relevant[0]
        conclusion = latest.get("conclusion")
        status = (
            "success"
            if conclusion == "success"
            else conclusion or latest.get("status") or "unverified"
        )
        return {
            "status": status,
            "conclusion": conclusion,
            "run_name": latest.get("name"),
            "updated_at": latest.get("updated_at"),
            "page_url": AUTOMATION_STATUS_URL,
        }
    except Exception as error:
        return {
            "status": "unavailable",
            "conclusion": None,
            "run_name": None,
            "updated_at": None,
            "page_url": AUTOMATION_STATUS_URL,
            "error": str(error),
        }


def fetch_provider_update_timestamp(
    dataset_name,
    session=None,
    timeout=15,
):
    release_tag = DATASETS.get(dataset_name)
    if not release_tag:
        return None

    http = session or requests
    try:
        release_response = http.get(
            f"{RELEASE_API_URL}/{release_tag}",
            timeout=timeout,
        )
        release_response.raise_for_status()
        release = release_response.json()

        asset = next(
            (
                item for item in release.get("assets", [])
                if item.get("name") == "timestamp.json"
            ),
            None,
        )
        if not asset:
            return None

        timestamp_response = http.get(
            asset["browser_download_url"],
            timeout=timeout,
        )
        timestamp_response.raise_for_status()
        payload = timestamp_response.json()
        return parse_provider_timestamp(payload.get("last_updated"))
    except Exception:
        return None


def classify_freshness(
    retrieval_timestamp,
    provider_timestamp,
    workflow_status,
    source_available=True,
    now=None,
) -> str:
    if not source_available:
        return "unavailable"

    retrieval = parse_provider_timestamp(retrieval_timestamp)
    provider = parse_provider_timestamp(provider_timestamp)
    current_time = now or utc_now()

    if retrieval is None and provider is None:
        return "unverified"
    if retrieval is None or provider is None:
        return "unverified"

    if workflow_status not in (None, "", "success"):
        return "delayed"

    age = max(
        abs((current_time - retrieval).total_seconds()),
        abs((current_time - provider).total_seconds()),
    )
    if age > 7 * 24 * 60 * 60:
        return "stale"

    if max(
        (current_time - retrieval).total_seconds(),
        (current_time - provider).total_seconds(),
    ) > 72 * 60 * 60:
        return "delayed"

    return "current"


def get_local_dataset_metadata() -> list[dict]:
    metadata = []
    tables = ("schedules", "team_stats", "player_stats", "rosters")

    with get_read_connection() as conn:
        for name in tables:
            try:
                count = conn.execute(
                    f"SELECT COUNT(*) FROM {name}"
                ).fetchone()[0]
                columns = {
                    row[0]
                    for row in conn.execute(
                        f"DESCRIBE {name}"
                    ).fetchall()
                }
                week_expression = "NULL"
                if "week" in columns:
                    week_expression = "MAX(week)"
                    if (
                        name == "schedules"
                        and {"game_type", "home_score", "away_score"}.issubset(columns)
                    ):
                        week_expression = """
                            MAX(CASE
                                WHEN season = (SELECT MAX(season) FROM schedules)
                                 AND game_type = 'REG'
                                 AND home_score IS NOT NULL
                                 AND away_score IS NOT NULL
                                THEN week
                            END)
                        """
                    elif (
                        name in {"team_stats", "player_stats"}
                        and "season_type" in columns
                    ):
                        week_expression = f"""
                            MAX(CASE
                                WHEN season = (SELECT MAX(season) FROM {name})
                                 AND season_type = 'REG'
                                THEN week
                            END)
                        """
                latest = conn.execute(f"""
                    SELECT MAX(season), {week_expression}
                    FROM {name}
                """).fetchone()
                metadata.append({
                    "dataset": name,
                    "row_count": count,
                    "latest_season": latest[0] if latest else None,
                    "latest_week": latest[1] if latest and len(latest) > 1 else None,
                })
            except Exception:
                metadata.append({
                    "dataset": name,
                    "row_count": None,
                    "latest_season": None,
                    "latest_week": None,
                })
    return metadata


def record_dataset_freshness(
    dataset_name,
    retrieval_timestamp,
    provider_timestamp=_UNSET,
    workflow_status=_UNSET,
    latest_season=None,
    latest_week=None,
    row_count=None,
    source_available=True,
    details=None,
) -> dict:
    """Persist retrieval metadata without erasing unmentioned source status."""

    existing = get_dataset_freshness(dataset_name)
    previous = existing if isinstance(existing, dict) else {}
    provider_timestamp = (
        previous.get("provider_updated_at")
        if provider_timestamp is _UNSET
        else provider_timestamp
    )
    workflow_status = (
        previous.get("workflow_status")
        if workflow_status is _UNSET
        else workflow_status
    )
    retrieval = parse_provider_timestamp(retrieval_timestamp)
    provider = parse_provider_timestamp(provider_timestamp)
    checked = utc_now()

    classification = classify_freshness(
        retrieval,
        provider,
        workflow_status,
        source_available=source_available,
        now=checked,
    )

    record = {
        "dataset_name": dataset_name,
        "retrieved_at": retrieval.isoformat() if retrieval else None,
        "provider_updated_at": provider.isoformat() if provider else None,
        "workflow_status": workflow_status,
        "latest_season": latest_season,
        "latest_week": latest_week,
        "row_count": row_count,
        "classification": classification,
        "checked_at": checked.isoformat(),
        "details": details,
    }

    with get_connection() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO dataset_freshness
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            record["dataset_name"],
            record["retrieved_at"],
            record["provider_updated_at"],
            record["workflow_status"],
            record["latest_season"],
            record["latest_week"],
            record["row_count"],
            record["classification"],
            record["checked_at"],
            record["details"],
        ])

    return record


def refresh_dataset_freshness(session=None) -> list[dict]:
    workflow = fetch_nflverse_workflow_status(session=session)
    workflow_status = workflow["status"]
    records = []

    local_metadata = get_local_dataset_metadata()
    local_metadata.append({
        "dataset": "play_by_play",
        "row_count": None,
        "latest_season": None,
        "latest_week": None,
    })
    for dataset_name in (
        "snap_counts",
        "participation",
        "nextgen_stats_passing",
        "nextgen_stats_receiving",
        "nextgen_stats_rushing",
    ):
        existing = get_dataset_freshness(dataset_name)
        if existing:
            local_metadata.append({
                "dataset": dataset_name,
                "row_count": existing.get("row_count"),
                "latest_season": existing.get("latest_season"),
                "latest_week": existing.get("latest_week"),
            })
    for item in local_metadata:
        dataset_name = item["dataset"]
        provider = fetch_provider_update_timestamp(
            dataset_name,
            session=session,
        )
        existing = get_dataset_freshness(dataset_name)
        latest_season = item["latest_season"]
        latest_week = item["latest_week"]
        row_count = item["row_count"]
        if existing:
            latest_season = latest_season or existing.get("latest_season")
            latest_week = latest_week or existing.get("latest_week")
            row_count = row_count or existing.get("row_count")
        retrieval = (
            existing.get("retrieved_at")
            if existing
            else None
        )

        if retrieval is None:
            with get_connection() as conn:
                row = conn.execute("""
                    SELECT updated_at
                    FROM data_registry
                    WHERE table_name = ?
                """, [dataset_name]).fetchone()
            if row:
                retrieval = str(row[0])

        records.append(record_dataset_freshness(
            dataset_name,
            retrieval_timestamp=retrieval,
            provider_timestamp=provider.isoformat() if provider else None,
            workflow_status=workflow_status,
            latest_season=latest_season,
            latest_week=latest_week,
            row_count=row_count,
            source_available=workflow["status"] != "unavailable",
            details=json.dumps(workflow, default=str),
        ))

    return records


def get_dataset_freshness(dataset_name=None) -> dict | list[dict]:
    with get_read_connection() as conn:
        if dataset_name:
            row = conn.execute("""
                SELECT
                    dataset_name,
                    retrieved_at,
                    provider_updated_at,
                    workflow_status,
                    latest_season,
                    latest_week,
                    row_count,
                    classification,
                    checked_at,
                    details
                FROM dataset_freshness
                WHERE dataset_name = ?
            """, [dataset_name]).fetchone()
            if not row:
                return None
            columns = [
                "dataset_name",
                "retrieved_at",
                "provider_updated_at",
                "workflow_status",
                "latest_season",
                "latest_week",
                "row_count",
                "classification",
                "checked_at",
                "details",
            ]
            return dict(zip(columns, row))

        rows = conn.execute("""
            SELECT
                dataset_name,
                retrieved_at,
                provider_updated_at,
                workflow_status,
                latest_season,
                latest_week,
                row_count,
                classification,
                checked_at,
                details
            FROM dataset_freshness
            ORDER BY dataset_name
        """).fetchall()
        columns = [
            "dataset_name",
            "retrieved_at",
            "provider_updated_at",
            "workflow_status",
            "latest_season",
            "latest_week",
            "row_count",
            "classification",
            "checked_at",
            "details",
        ]
        return [dict(zip(columns, row)) for row in rows]
