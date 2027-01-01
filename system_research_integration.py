"""Read-only cross-engine historical research integration."""

import duckdb
import pandas as pd

from individual_player_config import DB_PATH

from individual_player_performance import (
    load_individual_game_logs,
)

from individual_player_usage import (
    load_individual_usage,
)

from individual_player_opponents import (
    load_opponent_defensive_context,
)

from individual_player_environment import (
    load_individual_environment,
)

from individual_player_availability import (
    FAMILIES,
    load_availability_family,
)

from team_identity import normalize_team


VERSION = "1.0.0"

POSITIONS = ("QB", "RB", "WR", "TE")

PLAYER_KEYS = (
    "season",
    "game_id",
    "player_id",
    "team_normalized",
)

GAME_TEAM_KEYS = (
    "season",
    "game_id",
    "team_normalized",
)


def validate_identity(frame, keys):

    missing_columns = set(keys) - set(frame.columns)

    if missing_columns:

        raise ValueError(
            f"Missing identity columns: {missing_columns}"
        )

    if frame[list(keys)].isna().any().any():

        raise ValueError("Missing identity values")

    if frame.duplicated(list(keys)).any():

        raise ValueError("Duplicate identity records")

    return True


def identity_index(frame, keys):

    validate_identity(frame, keys)

    return set(
        frame[list(keys)].itertuples(
            index=False,
            name=None,
        )
    )


def validate_alignment(
    base,
    source,
    keys,
    require_complete=True,
):

    expected = identity_index(base, keys)

    observed = identity_index(source, keys)

    unexpected = observed - expected

    missing = expected - observed

    if unexpected:

        raise ValueError(
            f"Unexpected source identities: {len(unexpected)}"
        )

    if require_complete and missing:

        raise ValueError(
            f"Missing source identities: {len(missing)}"
        )

    return {
        "expected_records": len(expected),
        "observed_records": len(observed),
        "missing_records": len(missing),
        "unexpected_records": len(unexpected),
        "alignment_passed": True,
    }


def build_metric_coverage(
    frame,
    columns,
):

    rows = []

    for column in columns:

        available = column in frame.columns

        observed = (
            int(frame[column].notna().sum())
            if available else 0
        )

        total = len(frame)

        rows.append({
            "metric": column,
            "source_column_present": available,
            "records": total,
            "observed_records": observed,
            "missing_records": total - observed,
            "coverage_pct": (
                100.0 * observed / total
                if total else None
            ),
            "status": (
                "Source column unavailable"
                if not available
                else "No observations"
                if observed == 0
                else "Partial coverage"
                if observed < total
                else "Complete coverage"
            ),
        })

    return pd.DataFrame(rows)


def load_integrated_player_research(
    player_id,
    position,
    season=None,
    window=5,
    database_path=DB_PATH,
):

    if position not in POSITIONS:

        raise ValueError("Unsupported position")

    if window not in (3, 5, 8):

        raise ValueError("Unsupported window")

    logs = load_individual_game_logs(
        player_id,
        position,
        season=season,
        database_path=database_path,
    )

    validate_identity(logs, PLAYER_KEYS)

    if not logs["model_position"].eq(position).all():

        raise ValueError("Position alignment failed")

    result = {
        "version": VERSION,
        "player_id": player_id,
        "position": position,
        "season": season,
        "window": window,
        "logs": logs,
        "usage": {},
        "defense": pd.DataFrame(),
        "environment": pd.DataFrame(),
        "availability": {},
        "alignment": {},
        "coverage": {},
        "research_only": True,
        "publication_time_verified": False,
        "pregame_feature_eligible": False,
        "training_authorized": False,
        "prediction_authorized": False,
    }

    if logs.empty:

        return result

    usage = load_individual_usage(
        logs,
        position,
        window=window,
        database_path=database_path,
    )

    result["usage"] = usage

    for family, package in usage.items():

        records = package["records"]

        result["alignment"][f"usage:{family}"] = (
            validate_alignment(
                logs,
                records,
                PLAYER_KEYS,
            )
        )

        result["coverage"][f"usage:{family}"] = (
            build_metric_coverage(
                records,
                package["columns"],
            )
        )

    defense = load_opponent_defensive_context(
        logs,
        position,
        window=window,
        database_path=database_path,
    )

    result["defense"] = defense

    result["alignment"]["defense"] = (
        validate_alignment(
            logs,
            defense,
            PLAYER_KEYS,
            require_complete=False,
        )
    )

    if not defense.empty:

        if not defense["defense_team"].eq(
            defense["opponent_team"].map(
                normalize_team
            )
        ).all():

            raise ValueError(
                "Defensive opponent alignment failed"
            )

        if not defense["model_position"].eq(
            position
        ).all():

            raise ValueError(
                "Defensive position alignment failed"
            )

    defense_columns = [
        column
        for column in defense.columns
        if column.startswith("def_last_")
    ]

    result["coverage"]["defense"] = (
        build_metric_coverage(
            defense,
            defense_columns,
        )
    )

    environment = load_individual_environment(
        logs,
        database_path=database_path,
    )

    result["environment"] = environment

    result["alignment"]["environment"] = (
        validate_alignment(
            logs,
            environment,
            GAME_TEAM_KEYS,
        )
    )

    result["coverage"]["environment"] = (
        build_metric_coverage(
            environment,
            [
                "average_temperature_f",
                "average_wind_mph",
                "total_precipitation_mm",
                "average_humidity_pct",
            ],
        )
    )

    for family in FAMILIES:

        records = load_availability_family(
            logs,
            family,
            database_path=database_path,
        )

        result["availability"][family] = records

        result["alignment"][f"availability:{family}"] = (
            validate_alignment(
                logs,
                records,
                PLAYER_KEYS,
            )
        )

    return result


def summarize_integration(result):

    rows = []

    for family, alignment in result["alignment"].items():

        rows.append({
            "family": family,
            **alignment,
        })

    return pd.DataFrame(rows)


def summarize_integrated_coverage(result):

    frames = []

    for family, coverage in result["coverage"].items():

        frame = coverage.copy()

        frame.insert(0, "family", family)

        frames.append(frame)

    if not frames:

        return pd.DataFrame()

    return pd.concat(
        frames,
        ignore_index=True,
    )


def get_integration_policy():

    from player_model_guard import (
        get_authorization_status,
    )

    authorization = get_authorization_status()

    return {
        "version": VERSION,
        "approved_training_features":
            authorization["approved_training_features"],
        "approved_pregame_features":
            authorization["approved_pregame_features"],
        "read_only_research": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "permanent_prediction_storage_authorized": False,
        "production_ready": False,
    }
