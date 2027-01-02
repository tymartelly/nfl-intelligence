"""Unified NBA matchup-based prediction interface."""

import hashlib
import json

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import streamlit as st

from nba.config import (
    NBA_DATA_DIR,
    NBA_SEASON,
    NBA_POSITIONS,
    resolve_portable_path,
    resolve_report_paths,
    resolve_active_database,
)

from nba.prediction_dashboard import (
    LABELS,
    COMPONENTS,
    JointProbabilityEngine,
    load_dashboard_data,
    fingerprint,
)

from nba.upcoming_dashboard import load_preview

from nba.calibration.dashboard_adapter import (
    calculate_projection,
    render_validation_summary,
)

REPORTS = NBA_DATA_DIR / "reports"

KEYS = ["game_id", "player_id"]


@st.cache_data(show_spinner=False)
def load_internal_defensive_components(
    database_path, database_sha256, game_date, cutoff
):

    from nba.research.defensive_grading import (
        build_defensive_grades,
    )

    database = Path(database_path)

    actual_hash = hashlib.sha256(
        database.read_bytes()
    ).hexdigest()

    if actual_hash.lower() != database_sha256.lower():

        raise ValueError(
            "Defensive database integrity check failed."
        )

    with duckdb.connect(
        str(database), read_only=True
    ) as conn:

        grades = build_defensive_grades(
            conn, game_date, cutoff
        )

    return grades


def render_hit_probability(probability, threshold, binary=False):

    if not np.isfinite(probability):
        st.caption("Unavailable")
        return

    probability = float(np.clip(probability, 0, 1))
    percentage = probability * 100

    red = (220, 38, 38)
    yellow = (234, 179, 8)
    green = (22, 163, 74)

    if probability <= 0.5:
        start, end = red, yellow
        fraction = probability * 2
    else:
        start, end = yellow, green
        fraction = (probability - 0.5) * 2

    rgb = tuple(
        round(a + (b - a) * fraction)
        for a, b in zip(start, end)
    )

    color = "#{:02x}{:02x}{:02x}".format(*rgb)

    label = "Defensive grade"

    html = (
        '<div style="display:flex;flex-direction:column;'
        'align-items:center;justify-content:center;'
        'margin:0 auto;gap:5px;">'

        '<div style="width:76px;height:76px;'
        'border-radius:50%;position:relative;'
        f'background:conic-gradient({color} '
        f'{percentage:.2f}%,'
        'rgba(128,128,128,0.20) 0);">'

        '<div style="position:absolute;inset:7px;'
        'border-radius:50%;'
        'background:var(--secondary-background-color, #151922);'
        'display:flex;align-items:center;'
        'justify-content:center;">'

        f'<span style="color:{color};'
        'font-size:18px;font-weight:700;">'
        f'{percentage:.1f}%</span>'

        '</div></div>'

        '<div style="font-size:11px;'
        'text-align:center;line-height:1.2;">'
        f'{label}</div></div>'
    )

    st.html(html)





def load_defensive_matchup_grades(
    database_path,
    database_sha256,
    game_date,
    cutoff
):

    from nba.research.full_game_defensive_grading import (
        load_full_game_dvp
    )

    existing = load_internal_defensive_components(
        database_path,
        database_sha256,
        game_date,
        cutoff
    )

    try:
        full_game = load_full_game_dvp(game_date)

    except Exception as exc:
        st.warning(
            f"Full-game defensive rankings unavailable: {exc}"
        )
        full_game = None

    return existing, full_game


def render_matchup_grade(grades, opponent_id, position, target):
    return None



def render_defensive_context(feature, target):

    positional_fields = {
        "pts": "dvp_points_per36",
        "ast": "dvp_assists_per36",
        "reb": "dvp_rebounds_per36",
        "pra": "dvp_pra_per36",
        "fg3m": "dvp_threes_per36",
        "stl": "dvp_steals_per36",
        "blk": "dvp_blocks_per36",
    }

    general_fields = {
        "pts": "opponent_points_allowed",
        "ast": "opponent_assists_allowed",
        "reb": "opponent_rebounds_allowed",
        "fg3m": "opponent_threes_allowed",
        "stl": "opponent_steals_allowed",
        "blk": "opponent_blocks_allowed",
    }

    if target in ("dd", "td"):

        st.caption(
            "Joint statistical outcome probability."
        )
        return

    field = positional_fields.get(target)

    value = feature.get(field, np.nan)

    if pd.notna(value) and np.isfinite(float(value)):

        st.caption(
            f"Opponent allowance vs. estimated role: "
            f"{float(value):.2f} per 36 min"
        )
        return

    field = general_fields.get(target)

    value = feature.get(field, np.nan)

    if target == "pra":

        components = [
            feature.get(
                general_fields[t], np.nan
            )
            for t in ("pts", "ast", "reb")
        ]

        if all(pd.notna(v) for v in components):

            value = sum(float(v) for v in components)

    if pd.notna(value) and np.isfinite(float(value)):

        st.caption(
            f"Opponent team allowance: "
            f"{float(value):.2f} per game"
        )

    st.caption("Exact positional matchup unverified.")


def read_report(name):
    return resolve_report_paths(json.loads(
        (REPORTS / name).read_text(encoding="utf-8")
    ))


def _schedule_frame_from_payload(response_text):
    payload = json.loads(response_text)
    schedule = payload.get("leagueSchedule")
    if not isinstance(schedule, dict) or not isinstance(
        schedule.get("gameDates"), list
    ):
        raise ValueError("Unsupported NBA league schedule response.")

    rows = []
    for day in schedule["gameDates"]:
        if not isinstance(day, dict) or not isinstance(day.get("games"), list):
            raise ValueError("Invalid NBA league schedule game-date entry.")
        for game in day["games"]:
            rows.append(
                {
                    "gameId": game["gameId"],
                    "weekNumber": game["weekNumber"],
                    "gameStatus": game["gameStatus"],
                    "gameDateEst": game["gameDateEst"],
                    "gameDateTimeUTC": game["gameDateTimeUTC"],
                    "homeTeam_teamTricode": game["homeTeam"]["teamTricode"],
                    "awayTeam_teamTricode": game["awayTeam"]["teamTricode"],
                }
            )
    if not rows:
        raise ValueError("NBA league schedule response contains no games.")
    return pd.DataFrame.from_records(rows)


@st.cache_data(show_spinner=False)
def load_schedule(manifest_path, expected_hash):

    from nba_api.stats.endpoints.scheduleleaguev2 import (
        ScheduleLeagueV2,
    )

    from nba_api.stats.library.http import (
        NBAStatsResponse,
    )

    assert fingerprint(manifest_path) == expected_hash.upper()

    manifest = json.loads(
        Path(manifest_path).read_text(encoding="utf-8")
    )

    assert manifest["season"] == NBA_SEASON

    entry = next(
        item for item in manifest["datasets"]
        if item["dataset"] == "league_schedule"
        and item["status"] == "PASS"
    )

    path = resolve_portable_path(entry["path"])

    assert fingerprint(path) == entry["sha256"].upper()

    response_text = path.read_text(encoding="utf-8")
    response = NBAStatsResponse(
        response=response_text,
        status_code=200,
        url="https://stats.nba.com/stats/scheduleleaguev2",
    )

    endpoint = ScheduleLeagueV2(get_request=False)

    endpoint.nba_response = response

    try:
        endpoint.load_response()
        frame = next(
            (
                item for item in endpoint.get_data_frames()
                if "gameId" in item.columns
            ),
            None,
        )
    except IndexError:
        frame = None
    if frame is None:
        frame = _schedule_frame_from_payload(response_text)

    frame = frame[
        frame["gameId"].astype(str).str.startswith("00226")
    ].copy()

    frame = frame.rename(columns={
        "gameId": "game_id",
        "weekNumber": "week",
        "gameStatus": "status",
        "gameDateEst": "game_date",
        "gameDateTimeUTC": "tipoff",
        "homeTeam_teamTricode": "home_team",
        "awayTeam_teamTricode": "away_team",
    })

    frame["game_id"] = frame["game_id"].astype(str)

    frame["game_date"] = pd.to_datetime(
        frame["game_date"]
    ).dt.normalize()

    frame["tipoff"] = pd.to_datetime(
        frame["tipoff"], utc=True, errors="coerce"
    )

    frame["week"] = pd.to_numeric(
        frame["week"], errors="raise"
    ).astype(int)

    frame["status"] = pd.to_numeric(
        frame["status"], errors="raise"
    ).astype(int)

    assert not frame["game_id"].duplicated().any()

    return frame.sort_values(
        ["game_date", "tipoff", "game_id"]
    )


def get_schedule():

    snapshot = read_report(
        "nba13_working_database.json"
    )

    games = load_schedule(
        snapshot["core_manifest"],
        snapshot["core_manifest_sha256"],
    )

    return games, snapshot


def format_value(value, percentage=False, decimals=2):

    if pd.isna(value):
        return "Unavailable"

    if percentage:
        return f"{float(value):.1%}"

    return f"{float(value):.{decimals}f}"


def render_metrics(
    target,
    projection,
    average,
    minutes,
    lower,
    upper,
    interval_label="80% simulated interval",
):

    binary = target in ("dd", "td")

    a, b = st.columns(2)

    a.metric(
        "Occurrence probability"
        if binary else "Statistical projection",
        format_value(projection, binary),
    )

    b.metric(
        "Season average",
        format_value(average, binary),
    )

    c, d = st.columns(2)

    c.metric(
        "Projected minutes",
        format_value(minutes, decimals=1),
    )

    d.metric(
        "Occurrence estimate"
        if binary else interval_label,
        (
            "Conditional on playing"
            if binary else "Unavailable"
            if pd.isna(lower) or pd.isna(upper)
            else f"{lower:.1f} - {upper:.1f}"
        ),
    )


@st.fragment(run_every="1h")
def render_unified_predictions():

    st.title("NBA Player Predictions")

    try:
        games, snapshot = get_schedule()

    except Exception as exc:
        st.error(f"Schedule unavailable: {exc}")
        return

    now = pd.Timestamp.now(tz="UTC")

    st.selectbox(
        "Season",
        [NBA_SEASON],
        key="nba_unified_season",
    )


    today = now.tz_convert(
        "America/New_York"
    ).date()

    tomorrow = today + pd.Timedelta(days=1)

    game_dates = pd.to_datetime(
        games["game_date"]
    ).dt.date

    matchups = games[
        game_dates.isin([today, tomorrow])
    ].copy()

    matchups = matchups.sort_values(
        ["game_date", "tipoff", "game_id"]
    )

    if matchups.empty:
        st.info("No NBA games scheduled today or tomorrow.")
        return

    labels = {
        row.game_id:
            f"{row.away_team} @ {row.home_team} | "
            f"{row.game_date:%Y-%m-%d}"
        for row in matchups.itertuples()
    }

    game_ids = list(labels)

    future_matchups = matchups[
        matchups["status"].eq(1)
        & matchups["tipoff"].gt(now)
    ]

    default_game = (
        future_matchups.iloc[0]["game_id"]
        if not future_matchups.empty else game_ids[0]
    )

    game = st.selectbox(
        "Matchup",
        game_ids,
        index=game_ids.index(default_game),
        format_func=lambda value: labels[value],
        key=f"nba_unified_matchup_{today.isoformat()}",
    )

    game_row = matchups[
        matchups["game_id"] == game
    ].iloc[0]

    completed = game_row["status"] == 3

    upcoming = (
        game_row["status"] == 1
        and pd.notna(game_row["tipoff"])
        and game_row["tipoff"] > now
    )

    if completed:

        st.caption(
            "Completed game. Historical research estimates, "
            "not predictions. Operational use is not authorized; "
            "player selection reflects archived participation."
        )

    elif upcoming:
        pass

    else:

        st.caption(
            "Game in progress or scheduled tipoff has passed. "
            "No new pregame projection will be displayed."
        )

    position = st.radio(
        "Position",
        ["ALL"] + list(NBA_POSITIONS),
        horizontal=True,
        key="nba_unified_position_v2",
    )

    if not completed and not upcoming:

        st.info(
            "Pregame projections are unavailable for this "
            "game status."
        )

        return

    try:

        if completed:

            version = fingerprint(
                REPORTS / "nba10_probability_latest.json"
            )

            projections, history, residuals = (
                load_dashboard_data(version)
            )

            available = projections[
                projections["game_id"].eq(game)
            ].copy()

            available["display_position"] = (
                available["position"]
                .fillna("UNRESOLVED")
                .astype(str)
            )



        else:

            report, players, probabilities, features = (
                load_preview()
            )

            available = players[
                players["game_id"].eq(game)
                & players["scheduled_tipoff_utc"].gt(now)
            ].copy()

            available["display_position"] = (
                available["estimated_position"]
                .fillna("UNRESOLVED")
                .astype(str)
            )



            eligible = probabilities[KEYS].drop_duplicates()

            available = available.merge(
                eligible,
                on=KEYS,
                how="inner",
                validate="one_to_one",
            )

            from nba.research_dashboard import team_directory

            teams = team_directory().set_index(
                "team_id"
            )["abbreviation"]

            available["team_name"] = (
                available["team_id"].map(teams)
            )

    except Exception as exc:

        st.error(f"Projection data unavailable: {exc}")
        return

    if upcoming:

        try:
            from nba.automation.depth_chart_positions import (
                apply_positions
            )

            if (
                snapshot["database_sha256"].lower()
                != report["database_sha256"].lower()
            ):
                raise ValueError(
                    "Roster and prediction snapshots differ."
                )

            available = apply_positions(
                available,
                snapshot["database_sha256"]
            )

        except Exception as exc:
            st.warning(
                f"Roster verification unavailable: {exc}"
            )
            return

        blocked = (
            available["_team_conflict"]
            | available["_identity_unverified"]
        )

        if blocked.any():
            st.caption(
                f"{int(blocked.sum())} player(s) withheld "
                "because current team affiliation or identity "
                "could not be verified."
            )

        available = available.loc[~blocked].copy()

    if position != "ALL":

        available = available[
            available["display_position"].eq(position)
        ].copy()

    if available.empty:

        st.info(
            "No eligible projections for this matchup and "
            "position. Historical estimates are limited to "
            "evaluated holdout games; upcoming estimates "
            "require an existing prospective snapshot."
        )

        return


    available = available.copy()

    available["_start_rate"] = 0.0
    available["_rotation_minutes"] = 0.0

    try:
        snapshot_path = REPORTS / "nba13_working_database.json"

        snapshot = json.loads(
            snapshot_path.read_text(encoding="utf-8")
        )

        database, _ = resolve_active_database()

        with duckdb.connect(
            str(database), read_only=True
        ) as conn:

            rotation = conn.execute("""
                WITH recent AS (
                    SELECT
                        p.player_id,
                        p.team_id,
                        p.minutes,
                        CASE
                            WHEN UPPER(TRIM(p.source_position))
                                IN ('G','F','C','PG','SG','SF','PF',
                                    'G-F','F-G','F-C','C-F')
                            THEN 1
                            ELSE 0
                        END AS started,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.player_id, p.team_id
                            ORDER BY s.game_date DESC, p.game_id DESC
                        ) AS rn
                    FROM nba_player_game_traditional p
                    JOIN nba_schedule s
                        ON p.game_id = s.game_id
                        AND p.season = s.season
                    WHERE p.season = '2026-27'
                        AND s.game_status = 3
                        AND s.game_date < ?
                        AND p.retrieved_at <= ?
                        AND p.participation_status = 'PLAYED'
                        AND p.minutes > 0
                )
                SELECT
                    player_id,
                    team_id,
                    AVG(started) AS start_rate,
                    AVG(minutes) AS rotation_minutes
                FROM recent
                WHERE rn <= 5
                GROUP BY player_id, team_id
            """, [
                pd.Timestamp(game_row["game_date"]).date(),
                min(now, game_row["tipoff"]).to_pydatetime()
            ]).df()

        available = available.drop(
            columns=["_start_rate", "_rotation_minutes"]
        ).merge(
            rotation.rename(columns={
                "start_rate": "_start_rate",
                "rotation_minutes": "_rotation_minutes"
            }),
            on=["player_id", "team_id"],
            how="left",
            validate="many_to_one"
        )

    except Exception as exc:
        st.caption(f"Starting history unavailable: {exc}")

    if upcoming and "projected_minutes_baseline" in features.columns:

        minute_lookup = features[
            features["game_id"].eq(game)
        ].drop_duplicates("player_id").set_index(
            "player_id"
        )["projected_minutes_baseline"]

        available["_projected_minutes"] = pd.to_numeric(
            available["player_id"].map(minute_lookup),
            errors="coerce"
        )

    else:
        available["_projected_minutes"] = pd.to_numeric(
            available.get(
                "projected_minutes_baseline",
                available["_rotation_minutes"]
            ),
            errors="coerce"
        )

    available["_projected_minutes"] = (
        available["_projected_minutes"].fillna(
            available["_rotation_minutes"]
        ).fillna(0)
    )

    available["_likely_starter"] = (
        available["_start_rate"].fillna(0) >= 0.60
    )

    if upcoming:

        available = available.sort_values(
            [
                "_espn_starter",
                "_espn_rank",
                "_projected_minutes",
                "_start_rate",
                "player_id"
            ],
            ascending=[
                False, True, False, False, True
            ]
        )

    else:

        available = available.sort_values(
            [
                "_likely_starter",
                "_projected_minutes",
                "_start_rate",
                "player_id"
            ],
            ascending=[
                False, False, False, True
            ]
        )

    player_labels = {
        int(row.player_id):
            f"{row.player_name} | {row.team_name} | {row.display_position}"
        for row in available.itertuples()
    }

    player = st.selectbox(
        "Player",
        list(player_labels),
        format_func=lambda value: player_labels[value],
        key=f"nba_unified_player_{game}_{position}",
    )

    row = available[
        available["player_id"].eq(player)
    ].iloc[0]

    st.divider()

    if upcoming:

        from nba.automation.availability import get_availability

        try:
            availability = get_availability(
                game,
                player,
                row["team_id"],
            )
        except Exception as exc:
            st.warning(
                f"Injury verification unavailable: {exc}"
            )
            availability = "UNKNOWN"

        if availability == "OUT":

            st.error(
                "OUT - Official NBA injury report. "
                "Upcoming prediction unavailable."
            )

            return

        elif availability in (
            "QUESTIONABLE", "DOUBTFUL", "PROBABLE"
        ):

            st.warning(
                f"Official injury status: {availability}. "
                "Projection assumes participation."
            )

        elif availability == "AVAILABLE":

            st.success(
                "Available - Official NBA injury report."
            )

        elif availability == "STALE":
            # Freshness classification is preserved; the visible banner is suppressed.
            pass



    position = str(row["display_position"])

    targets = (
        "pts", "ast", "reb",
        "pra", "fg3m", "stl",
        "blk", "dd", "td",
    )

    metric_labels = {
        "pts": "Points",
        "ast": "Assists",
        "reb": "Rebounds",
        "pra": "Points + Rebounds + Assists",
        "fg3m": "Three-Pointers Made",
        "stl": "Steals",
        "blk": "Blocks",
        "dd": "Double-Double",
        "td": "Triple-Double",
    }

    predictions = {}
    averages = {}
    hit_probabilities = {}
    hit_thresholds = {}

    if completed:

        engine = JointProbabilityEngine(residuals)

        means = {
            component: float(
                row[component + "_projection"]
            )
            for component in COMPONENTS
        }

        seed = int.from_bytes(
            hashlib.sha256(
                f"{game}:{player}".encode()
            ).digest()[:4],
            "big",
        )

        draws = engine.simulate(means, seed=seed)

        prior = history[
            history["player_id"].eq(player)
            & history["game_date"].lt(
                pd.Timestamp(row["game_date"])
            )
        ].sort_values("game_date")

        for target in targets:

            predictions[target] = (
                float(draws[target].mean())
                if target in ("dd", "td")
                else row.get(
                    target + "_projection", np.nan
                )
            )

            averages[target] = (
                prior[target].mean()
                if target in prior.columns
                else np.nan
            )

        minutes = row.get(
            "projected_minutes_baseline", np.nan
        )

        method = "Experimental historical replay"

    else:

        lines = probabilities[
            probabilities["game_id"].eq(game)
            & probabilities["player_id"].eq(player)
        ]

        if lines.empty:
            st.info("Statistical projections unavailable.")
            return

        feature_rows = features[
            features["game_id"].eq(game)
            & features["player_id"].eq(player)
        ]

        feature = (
            feature_rows.iloc[0]
            if not feature_rows.empty
            else {}
        )

        minutes = feature.get(
            "projected_minutes_baseline", np.nan
        )

        as_of = pd.Timestamp(report["as_of"])
        age = (now - as_of).total_seconds() / 60



        method = "Provisional calibrated"

        try:

            projection_path = (
                resolve_portable_path(report["directory"])
                / "projections.csv"
            )

            assert fingerprint(projection_path) == (
                report["file_sha256"]["projections"]
            )

            point_data = pd.read_csv(
                projection_path,
                dtype={"game_id": str},
            )

            point_rows = point_data[
                point_data["game_id"].eq(game)
                & point_data["player_id"].eq(player)
            ]

            assert len(point_rows) == 1

            point_row = point_rows.iloc[0]

            means = {
                component: float(
                    point_row[component + "_projection"]
                )
                for component in COMPONENTS
            }

            for target in targets:

                result = calculate_projection(
                    game,
                    player,
                    target,
                    means,
                    minutes,
                    method,
                    80,
                )

                predictions[target] = float(
                    result["projection"]
                )

                hit_probabilities[target] = float(
                    result["hit_probability"]
                )

                hit_thresholds[target] = int(
                    result["hit_threshold"]
                )

        except Exception as exc:

            st.warning(
                f"Calibration adapter unavailable: {exc}. "
                "Displaying original archived projections."
            )

            method = "Original V1 fallback"

            # Keep all nine targets on the same engine.
            predictions = {}
            hit_probabilities = {}
            hit_thresholds = {}

            for target in targets:

                target_lines = lines[
                    lines["target"].eq(target)
                ]

                predictions[target] = (
                    float(
                        target_lines.iloc[0]["simulation_mean"]
                    )
                    if not target_lines.empty
                    else np.nan
                )

        for target in targets:

            averages[target] = feature.get(
                f"season_{target}_mean", np.nan
            )


    if upcoming and not completed:
        try:
            from top_picks.projection_store import save_projection

            for target, value in predictions.items():
                if target in ("dd", "td"):
                    continue

                save_projection(
                    sport="NBA",
                    game_id=game,
                    player_id=player,
                    target=target,
                    projection=value,
                    player_name=row["player_name"],
                    team=row["team_name"],
                    position=position,
                    start=game_row["tipoff"],
                    matchup=(
                        f'{game_row["away_team"]} @ '
                        f'{game_row["home_team"]}'
                    ),
                )

        except Exception as exc:
            st.caption(f"Top Picks capture unavailable: {exc}")

    headshot_url = (
        "https://cdn.nba.com/headshots/nba/latest/"
        f"260x190/{int(player)}.png"
    )

    photo, details = st.columns(
        [1, 5],
        vertical_alignment="center"
    )

    with photo:
        st.image(headshot_url, width=140)

    with details:

        st.subheader(row["player_name"])

        st.caption(
            f'{row["team_name"]} | {position} | '
            f'Projected minutes: {format_value(minutes, decimals=1)}'
        )

    from nba.player_performance_chart import (
        render_stat_chart
    )

    render_stat_chart(
        snapshot=snapshot,
        player=player,
        game_row=game_row,
        predictions=predictions,
        averages=averages,
        labels=metric_labels
    )

    if completed:

        st.caption(
            "Experimental historical research estimates. "
            "These are not pregame predictions."
        )

        with st.expander("Previous player performances"):

            if not prior.empty:

                display_columns = [
                    "game_date", "team_id"
                ] + [
                    target for target in targets
                    if target in prior.columns
                ]

                st.dataframe(
                    prior[display_columns].sort_values(
                        "game_date", ascending=False
                    ),
                    hide_index=True,
                    width="stretch",
                )

        pass

    else:

        pass

        pass

    pass
