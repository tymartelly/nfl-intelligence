"""Statistical output presentation for the player dashboard."""

import streamlit as st

from player_dashboard_config import (
    TARGET_LABELS,
    TARGET_SOURCE_COLUMNS,
    get_position_targets,
)

from player_prediction_records import (
    build_synthetic_output_record,
)

VERSION = "1.0.0"
UNIFIED_COMPONENTS = (
    ("Defense against specific positions", ("defense_against_positions",)),
    ("Offensive EPA", ("offensive_epa",)),
    ("Defensive EPA", ("defensive_epa",)),
    ("Opponent defensive strength", ("opponent_defense",)),
    ("Target share", ("target_share",)),
    ("Red-zone usage", ("red_zone_usage",)),
    ("Team offensive tendencies", ("offensive_tendencies",)),
    ("Season average", ("season_average",)),
)
SEASON_AVERAGE_SOURCE = {
    "passing_yards": "passing_yards",
    "passing_attempts": "attempts",
    "rushing_yards": "rushing_yards",
    "rushing_attempts": "carries",
    "receiving_yards": "receiving_yards",
    "receptions": "receptions",
}


def build_output_availability(position, target):

    if target not in get_position_targets(position):

        raise ValueError(
            "Unsupported position-target pair"
        )

    return {
        "position": position,
        "target_name": target,
        "expected_value": None,
        "median_value": None,
        "standard_deviation": None,
        "interval_lower": None,
        "interval_upper": None,
        "output_available": False,
        "model_trained": False,
        "empirically_validated": False,
        "prediction_authorized": False,
        "status": "No authorized statistical output",
    }


def build_synthetic_display_fixture():

    return build_synthetic_output_record(
        game_id="synthetic_display_game",
        player_id="synthetic_display_player",
        position="QB",
        target_name="passing_yards",
        model_id="synthetic_display_model",
        run_id="synthetic_display_run",
        validation_tier="retrospective",
        created_at_utc="2022-10-09T14:00:00Z",
        reference_kickoff_utc="2022-10-09T17:00:00Z",
        expected_value=100.0,
        median_value=100.0,
        standard_deviation=20.0,
        quantiles={
            0.05: 65.0,
            0.10: 75.0,
            0.25: 85.0,
            0.50: 100.0,
            0.75: 115.0,
            0.90: 125.0,
            0.95: 135.0,
        },
    )


def _contextual_estimate_original(position, target, game, player):
    """Attempt the contextual candidate path; returns (result, denial reason)."""
    from contextual_model_inference import (
        ContextualInferenceError,
        infer_contextual_experimental_projection,
    )

    team = player.get("team_normalized") if hasattr(player, "get") else None
    if not team:
        return None, "The selected player's team identifier is unavailable."
    try:
        return infer_contextual_experimental_projection(
            position=position, outcome=target, game_id=str(game["game_id"]),
            player_id=str(player["player_id"]), team=str(team),
            cutoff_utc=game["cutoff_utc"], kickoff_utc=game["kickoff_utc"],
        ), None
    except ContextualInferenceError as exc:
        return None, str(exc)


_SEASON_AVERAGE_CACHE = {}


def _season_average(position, target, game, player):
    source = SEASON_AVERAGE_SOURCE.get(target) or TARGET_SOURCE_COLUMNS.get(target)
    if source is None:
        return None, 0
    from player_feature_data import CURRENT_DB_PATH, build_pregame_features

    stat = CURRENT_DB_PATH.stat()
    key = (
        str(game["game_id"]), str(player["player_id"]), str(game["cutoff_utc"]),
        int(game["season"]), source, stat.st_mtime_ns, stat.st_size,
    )
    if key not in _SEASON_AVERAGE_CACHE:
        if len(_SEASON_AVERAGE_CACHE) > 4096:
            _SEASON_AVERAGE_CACHE.clear()
        _SEASON_AVERAGE_CACHE[key] = _compute_season_average(
            build_pregame_features, source, game, player
        )
    return _SEASON_AVERAGE_CACHE[key]


def _compute_season_average(build_pregame_features, source, game, player):
    try:
        package = build_pregame_features(
            game_id=str(game["game_id"]),
            player_id=str(player["player_id"]),
            cutoff_utc=game["cutoff_utc"],
            season=int(game["season"]),
        )
    except ValueError:
        return None, 0
    values = [
        row[source]
        for row in package.get("feature_source_observations", [])
        if source in row and row[source] is not None
    ]
    if not values:
        return None, 0
    return float(sum(values) / len(values)), len(values)


def _render_contextual_estimate(result):
    st.metric("Projection", f'{result["estimate"]:.2f}')
    st.caption("Experimental projection | Not independently validated")


def render_contextual_research_candidates(game, player, position, target, consumed=frozenset()):
    if int(game["season"]) != 2026:
        return

    key = f'contextual_research_{game["game_id"]}_{player["player_id"]}_{position}_{target}'
    with st.expander(
        "Contextual research features", key=key, on_change="rerun",
    ) as panel:
        if not panel.open:
            return
        if consumed:
            st.warning(
                "Retrospective research only. Rows marked as consumed are inputs to "
                "the contextual candidate model that produced the estimate above; "
                "all other rows are not inputs to any estimate."
            )
        else:
            st.warning(
                "Retrospective research only. These values are not inputs to the "
                "shadow estimate; source publication and game completion are unverified."
            )
        team = player.get("team_normalized")
        if not team:
            st.error("The selected player's team identifier is unavailable.")
            return

        from contextual_pregame_features import build_contextual_research_features
        import duckdb

        window = st.selectbox(
            "Research history window",
            ("season_to_date", "last_1", "last_3", "last_5", "last_8"),
            format_func=lambda value: value.replace("_", " ").capitalize(),
            key=f"{key}_window",
        )
        try:
            context = build_contextual_research_features(
                str(game["game_id"]), str(player["player_id"]), str(team),
                game["cutoff_utc"], position=position, window=window,
            )
        except (ValueError, LookupError, OSError, duckdb.Error) as exc:
            st.error(f"Contextual research features unavailable: {exc}")
            return

        st.caption(
            f'Statistical input season: 2026. Play-by-play archive retrieved '
            f'{context["source_retrieved_at_utc"]}. '
            "Reported coverage is retrospective, not verified pregame eligibility."
        )
        st.dataframe(
            [
                {
                    "Group": row["feature_group"],
                    "Feature": row["feature_id"],
                    "Definition": row["definition"],
                    "Value": None if row["value"] is None else str(row["value"]),
                    "Coverage": row["missing_status"],
                    "Missing reason": row["missing_reason"],
                    "Observations": row["sample_count"],
                    "Source": row["source_dataset"],
                    "Source version": row["source_version"],
                    "Source time/date": row["source_timestamp_utc"],
                    "Observation cutoff": row["observation_cutoff_utc"],
                    "Lineage": row["transformation_lineage"],
                    "Eligibility": row["eligibility_classification"],
                    "Consumed by model": bool(
                        row["consumed_by_trained_model"]
                        or (row["feature_id"], row["window"]) in consumed
                    ),
                }
                for row in context["features"]
            ],
            hide_index=True,
            width="stretch",
            alt="Retrospective contextual feature values and source coverage",
        )
        consumed_groups = {
            row["feature_group"]
            for row in context["features"]
            if (row["feature_id"], row["window"]) in consumed
        }
        with st.expander("Unified 2026 component status"):
            st.dataframe(
                [
                    {
                        "Component": name,
                        "Context group(s)": ", ".join(group_keys),
                        "Status": (
                            "available" if any(
                                context["group_status"].get(group) == "available_research_only"
                                for group in group_keys
                            )
                            else "partial_or_unavailable"
                        ),
                        "Consumed by model": bool(set(group_keys) & consumed_groups),
                    }
                    for name, group_keys in UNIFIED_COMPONENTS
                ],
                hide_index=True,
                width="stretch",
                alt="Unified upcoming-game component availability and model use",
            )
        st.caption(
            "Group status: " + "; ".join(
                f'{name.replace("_", " ")}: {status.replace("_", " ")}'
                for name, status in context["group_status"].items()
            )
        )
        st.caption(
            "Unavailable groups: " + "; ".join(
                f'{name.replace("_", " ")}: {reason}'
                for name, reason in context["unavailable_groups"].items()
            )
        )
        st.caption(
            "Partial groups: " + "; ".join(
                f'{name.replace("_", " ")}: {reason}'
                for name, reason in context["partial_groups"].items()
            )
        )


def _render_original_shadow_estimate(position, target, game, player):
    from player_feature_data import build_pregame_features
    from historical_research_inference import (
        infer_prospective_shadow,
        HistoricalInferenceError,
    )
    from player_runtime_evidence import (
        assess_runtime_evidence, DEFAULT_SOURCE_ROOT, DEFAULT_TIMESTAMP_ROOT,
    )

    try:
        package = build_pregame_features(
            game_id=str(game["game_id"]),
            player_id=str(player["player_id"]),
            cutoff_utc=game["cutoff_utc"],
            season=int(game["season"]),
        )
        runtime = assess_runtime_evidence(
            source_root=DEFAULT_SOURCE_ROOT,
            timestamp_root=DEFAULT_TIMESTAMP_ROOT,
            cutoff_utc=game["cutoff_utc"],
            game_id=str(game["game_id"]),
            player_id=str(player["player_id"]),
            season=int(game["season"]),
            position=position,
        )
        result = infer_prospective_shadow(
            position=position,
            outcome=target,
            feature_values=package["features"],
            game_id=package["game_id"],
            player_id=package["player_id"],
            cutoff_utc=package["cutoff_utc"],
            kickoff_utc=game["kickoff_utc"],
            authorization_facts=runtime["facts"],
        )
    except (ValueError, HistoricalInferenceError) as exc:
        columns = st.columns(4)
        for column, label in zip(
            columns,
            (
                "Expected Value",
                "Median",
                "Standard Deviation",
                "Uncertainty Interval",
            ),
        ):
            column.metric(label, "Unavailable")
        st.warning(f"Upcoming estimate unavailable: {exc}")
        return

    st.metric(
        "Experimental Shadow Estimate",
        f'{result["estimate"]:.2f}',
    )
    pass  # Hidden technical display
    st.caption(
        f'Original model {result["model_id"]} ({result["model_family"]}, '
        f'SHA-256 {result["artifact_sha256"][:12]}). '
        f'Input season: {package["season"]}; coefficients trained in 2016-2022.'
    )
    st.warning(
        "Prior-game completion and statistics publication times have "
        "not been independently verified for these inputs."
    )


def render_statistical_overview(
    position,
    target,
    game=None,
    player=None,
):

    from nfl_player_performance_chart import (
        render_nfl_stat_chart
    )

    if game is None or player is None:
        st.info("Select a player and matchup.")
        return

    result, reason = _contextual_estimate(
        position, target, game, player
    )

    prediction = (
        result["estimate"]
        if result is not None
        else None
    )


    if prediction is not None:
        try:
            import pandas as pd
            from top_picks.projection_store import save_projection

            if (
                int(game["season"]) == 2026
                and pd.Timestamp(game["kickoff_utc"])
                > pd.Timestamp.now(tz="UTC")
                and player.get("selectable", False)
            ):
                save_projection(
                    sport="NFL",
                    game_id=game["game_id"],
                    player_id=player["player_id"],
                    target=target,
                    projection=prediction,
                    player_name=player["player_display_name"],
                    team=player["team_normalized"],
                    position=position,
                    start=game["kickoff_utc"],
                    matchup=game["matchup_label"],
                )
        except Exception as exc:
            st.caption(f"Top Picks capture unavailable: {exc}")

    average, observations = _season_average(
        position, target, game, player
    )

    source = (
        SEASON_AVERAGE_SOURCE.get(target)
        or TARGET_SOURCE_COLUMNS.get(target)
    )

    render_nfl_stat_chart(
        position=position,
        target=target,
        game=game,
        player=player,
        prediction=prediction,
        season_average=average,
        source_column=source,
    )

    st.caption(
        "Experimental projections | "
        "Not independently validated"
    )

    if result is None:
        st.caption("Projection unavailable.")


def render_synthetic_output_fixture():

    package = build_synthetic_display_fixture()

    record = package["record"]

    st.warning(
        "SYNTHETIC DISPLAY TEST ONLY. "
        "These manually supplied values do not describe "
        "the selected NFL player or matchup."
    )

    columns = st.columns(4)

    columns[0].metric(
        "Fixture Mean",
        f'{record["expected_value"]:.1f}',
    )

    columns[1].metric(
        "Fixture Median",
        f'{record["median_value"]:.1f}',
    )

    columns[2].metric(
        "Fixture Standard Deviation",
        f'{record["standard_deviation"]:.1f}',
    )

    columns[3].metric(
        "Fixture Central 90% Range",
        "65 - 135",
    )

    return package



# NFL SHARED PROJECTION FAST PATH

import json as _nfl_fast_json
import math as _nfl_fast_math

from pathlib import Path as _NFLFastPath
from functools import lru_cache as _nfl_fast_cache

from top_picks.projection_store import (
    key as _nfl_fast_key,
)


@_nfl_fast_cache(maxsize=4)
def _load_nfl_saved_projection_values(
    path,
    modified_ns,
    size,
):
    # Cache key includes mtime and size, so a newly published snapshot is reloaded.
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            payload = _nfl_fast_json.load(handle)

        if payload.get("sport", "NFL") != "NFL":
            return {}

        if not payload.get("complete"):
            return {}

        values = payload.get("values", {})

        if not isinstance(values, dict):
            return {}

        return values

    except (OSError, ValueError, TypeError):
        return {}


def _contextual_estimate(position, target, game, player):

    try:
        snapshot_path = (
            _NFLFastPath(__file__).resolve().parent
            / "data"
            / "top_picks"
            / "shared"
            / "nfl.json"
        )

        stat = snapshot_path.stat()

        # Served projections come from the published complete snapshot. Recomputing the
        # source revision is far too slow (minutes) to run per selection.
        saved_values = _load_nfl_saved_projection_values(
            str(snapshot_path),
            stat.st_mtime_ns,
            stat.st_size,
        )

        projection_key = _nfl_fast_key(
            game["game_id"],
            player["player_id"],
            target,
        )

        if projection_key in saved_values:

            saved_entry = saved_values[projection_key]

            estimate = saved_entry.get("projection")
            reason = saved_entry.get("reason")

            if estimate is None:
                return None, (
                    reason
                    or "No eligible saved projection."
                )

            estimate = float(estimate)

            if _nfl_fast_math.isfinite(estimate):
                return {
                    "estimate": estimate,
                    "source": "Current shared NFL projection",
                    "saved_projection": True,
                }, reason

    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        pass

    # Preserve original behavior for unpublished players,
    # historical predictions and other unsupported requests.

    return _contextual_estimate_original(
        position,
        target,
        game,
        player,
    )

