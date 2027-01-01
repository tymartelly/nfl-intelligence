from pathlib import Path

import duckdb

from player_dashboard_config import (
    get_dashboard_authorization,
)

from phase12_readiness_report import (
    build_operational_blocker_registry,
)

VERSION = "1.0.0"

DB_PATH = Path("data/nfl_intelligence.duckdb")


def load_dashboard_provenance(
    season,
    position,
    database_path=DB_PATH,
):

    if type(season) is not int or not 2016 <= season <= 2026:
        raise ValueError("Unsupported season")

    if position not in ("QB", "RB", "WR", "TE"):
        raise ValueError("Unsupported position")

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        catalog = connection.execute("""
            SELECT
                r.central_feature_id,
                r.source_engine,
                r.feature_family,
                r.source_feature_name,
                r.source_table,
                r.source_registry_version,
                r.source_classification,
                r.candidate_feature,
                r.current_game_excluded,
                r.physical_column_resolved,
                r.research_only,
                t.lineage_verified,
                t.source_completion_verified,
                t.source_publication_verified,
                t.temporal_validation_status,
                r.pregame_feature_eligible,
                r.model_training_eligible
            FROM central_feature_registry r
            LEFT JOIN central_temporal_catalog t
                USING (central_feature_id)
            ORDER BY
                r.source_engine,
                r.feature_family,
                r.central_feature_id
        """).df()

        quality = connection.execute("""
            SELECT
                source_engine,
                feature_family,
                central_feature_id,
                source_feature_name,
                model_position,
                audit_season,
                total_records,
                observed_records,
                missing_records,
                coverage_pct,
                quality_status
            FROM central_feature_quality
            WHERE audit_season = ?
              AND model_position = ?
            ORDER BY
                source_engine,
                feature_family,
                central_feature_id
        """, [season, position]).df()

        manifests = connection.execute("""
            SELECT
                build_id,
                season,
                captured_at_utc,
                season_fingerprint,
                fingerprint_version,
                code_sha256,
                source_lineage_verified,
                research_only,
                pregame_feature_eligible,
                model_training_eligible
            FROM central_source_manifest
            WHERE season = ?
            ORDER BY captured_at_utc DESC
        """, [season]).df()

    if catalog["central_feature_id"].duplicated().any():
        raise ValueError("Duplicate central feature identifiers")

    summary = {
        "registered_features": len(catalog),
        "candidate_features": int(
            catalog["candidate_feature"].eq(True).sum()
        ),
        "resolved_source_columns": int(
            catalog["physical_column_resolved"].eq(True).sum()
        ),
        "verified_lineage": int(
            catalog["lineage_verified"].eq(True).sum()
        ),
        "verified_completion": int(
            catalog["source_completion_verified"].eq(True).sum()
        ),
        "verified_publication": int(
            catalog["source_publication_verified"].eq(True).sum()
        ),
        "approved_pregame_features": int(
            catalog["pregame_feature_eligible"].eq(True).sum()
        ),
        "approved_training_features": int(
            catalog["model_training_eligible"].eq(True).sum()
        ),
        "position_quality_records": len(quality),
        "season_source_manifests": len(manifests),
    }

    return {
        "catalog": catalog,
        "quality": quality,
        "manifests": manifests,
        "summary": summary,
        "provenance_version": VERSION,
        "research_only": True,
        "prediction_authorized": False,
    }


def load_selected_context(
    season,
    game,
    player,
    database_path=DB_PATH,
):

    with duckdb.connect(
        str(database_path),
        read_only=True,
    ) as connection:

        context = connection.execute("""
            SELECT
                season,
                game_id,
                player_id,
                team_normalized,
                model_position,
                opponent_team,
                reference_kickoff_utc,
                reference_cutoff_utc,
                availability_matched,
                team_context_matched,
                defense_context_matched,
                matchup_identity_valid,
                source_availability_status,
                source_availability_reason,
                schedule_publication_verified,
                historical_participant_selected,
                publication_time_verified,
                pregame_feature_eligible,
                model_training_eligible
            FROM central_feature_context
            WHERE season = ?
              AND game_id = ?
              AND player_id = ?
              AND team_normalized = ?
        """, [
            season,
            game["game_id"],
            player["player_id"],
            player["team_normalized"],
        ]).df()

        availability = connection.execute("""
            SELECT *
            FROM central_feature_availability
            WHERE season = ?
              AND game_id = ?
              AND player_id = ?
              AND team_normalized = ?
        """, [
            season,
            game["game_id"],
            player["player_id"],
            player["team_normalized"],
        ]).df()

    if len(context) > 1 or len(availability) > 1:
        raise ValueError("Ambiguous selected player context")

    return {
        "context": context,
        "availability": availability,
        "context_available": not context.empty,
        "availability_record_present": not availability.empty,
        "pregame_population_verified": False,
        "prediction_authorized": False,
    }


def build_dashboard_readiness():

    authorization = get_dashboard_authorization()

    blockers = build_operational_blocker_registry()

    unresolved = blockers.loc[
        ~blockers["resolved"].eq(True)
    ].copy()

    return {
        "authorization": authorization,
        "blockers": blockers,
        "unresolved_blockers": len(unresolved),
        "historical_validation_complete": False,
        "empirical_calibration_complete": False,
        "production_ready": False,
    }
