"""Streamlit player prediction dashboard foundation."""

import streamlit as st
import pandas as pd

from dashboard_shared_components import (
    render_research_notice,
    render_source_scope_notice,
    render_cache_controls,
    render_integrated_research_summary,
)

from player_dashboard_defense import (
    render_defensive_matchup,
)

from player_dashboard_environment import (
    render_game_environment,
)

from player_dashboard_participation import (
    render_participation_research,
)


from player_dashboard_outputs import (
    render_statistical_overview,
)

from player_dashboard_distributions import (
    render_distribution_section,
)

from player_dashboard_historical import (
    render_historical_estimate,
    render_historical_distribution,
)

from player_dashboard_performance import (
    render_player_performance,
)


from player_dashboard_config import (
    DASHBOARD_TITLE,
    DASHBOARD_MODES,
    DASHBOARD_SECTIONS,
    SUPPORTED_SEASONS,
    POSITIONS,
    TARGET_LABELS,
    get_position_targets,
    get_dashboard_authorization,
)

from player_dashboard_games import (
    load_dashboard_games,
    get_available_weeks,
    select_week_games,
    select_dashboard_game,
)

from player_dashboard_players import (
    load_dashboard_players,
    select_dashboard_player,
)


from player_dashboard_quality import (
    render_dashboard_provenance,
    render_operational_status,
)



def render_saved_experimental_projections():
    from pathlib import Path
    import pandas as pd

    st.header("Combined 2026 Statistical Projections")

    st.warning(
        "Saved experimental research estimates. "
        "Not independently validated or authorized for operational use. "
        "These estimates were generated outside the original "
        "60-minute cutoff."
    )

    directory = Path("research_outputs")

    files = sorted(
        directory.glob("*_experimental_*.csv"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )

    required = {
        "game_id", "player", "player_id", "team",
        "position", "role", "target", "estimate",
        "status", "cutoff_utc", "classification",
        "operational_authorized", "generated_at_utc",
    }

    snapshots = {}

    for file in files:
        try:
            frame = pd.read_csv(file)

            if not required.issubset(frame.columns):
                continue

            frame = frame.loc[
                frame["game_id"].astype(str).str.startswith("2026_")
                & frame["classification"].eq("experimental_late_pregame")
                & frame["operational_authorized"].astype(str).str.lower().eq("false")
            ].copy()

            for game_id, rows in frame.groupby("game_id"):
                if game_id not in snapshots:
                    snapshots[game_id] = (file, rows.copy())

        except Exception as exc:
            st.caption(f"Could not read {file.name}: {exc}")

    if not snapshots:
        st.info("No saved experimental projections available.")
        return

    game_id = st.selectbox(
        "Matchup",
        list(snapshots),
        key="saved_projection_game",
    )

    file, df = snapshots[game_id]

    df["estimate"] = pd.to_numeric(
        df["estimate"], errors="coerce"
    )

    df.loc[
        ~df["status"].eq("EXPERIMENTAL"), "estimate"
    ] = float("nan")

    successful = int(df["estimate"].notna().sum())

    cols = st.columns(4)

    cols[0].metric("Successful projections", successful)
    cols[1].metric("Unavailable", len(df) - successful)
    cols[2].metric("Players", df["player_id"].nunique())
    cols[3].metric("Target coverage", df.loc[
        df["estimate"].notna(), ["position", "target"]
    ].drop_duplicates().shape[0])

    st.caption(f"Saved source: {file.name}")
    st.caption(
        "Read-only saved results. No models are rerun "
        "when viewing this page."
    )

    team = st.radio(
        "Team",
        ["All teams"] + sorted(df["team"].unique().tolist()),
        horizontal=True,
        key="saved_projection_team",
    )

    if team != "All teams":
        df = df.loc[df["team"].eq(team)]

    position = st.radio(
        "Position",
        ["All positions", "QB", "RB", "WR", "TE"],
        horizontal=True,
        key="saved_projection_position",
    )

    target_labels = {
        "passing_yards": "Passing Yards",
        "passing_attempts": "Passing Attempts",
        "rushing_yards": "Rushing Yards",
        "rushing_attempts": "Rushing Attempts",
        "receptions": "Receptions",
        "receiving_yards": "Receiving Yards",
    }

    position_targets = {
        "QB": ["passing_yards", "passing_attempts", "rushing_yards"],
        "RB": ["rushing_yards", "rushing_attempts", "receptions", "receiving_yards"],
        "WR": ["receptions", "receiving_yards"],
        "TE": ["receptions", "receiving_yards"],
    }

    positions = (
        list(position_targets)
        if position == "All positions"
        else [position]
    )

    for pos in positions:
        rows = df.loc[df["position"].eq(pos)]

        if rows.empty:
            continue

        st.subheader(pos)

        table = rows.pivot(
            index=["team", "player", "role"],
            columns="target",
            values="estimate",
        )

        table = table.reindex(
            columns=position_targets[pos]
        ).reset_index()

        table = table.rename(columns={
            "team": "Team",
            "player": "Player",
            "role": "Role",
            **target_labels,
        })

        st.dataframe(
            table,
            hide_index=True,
            width="stretch",
        )

    filtered = df if position == "All positions" else df.loc[
        df["position"].eq(position)
    ]

    unavailable = filtered.loc[
        filtered["estimate"].isna()
    ]

    if not unavailable.empty:
        with st.expander("Unavailable projections"):
            st.dataframe(
                unavailable[[
                    "team", "player", "position",
                    "target", "status"
                ]],
                hide_index=True,
            )

    with st.expander("Model components and projection timestamps"):
        columns = [
            "player", "position", "target", "estimate",
            "cutoff_utc", "generated_at_utc",
            "components", "contract_sha256",
        ]

        st.dataframe(
            filtered[[c for c in columns if c in filtered.columns]],
            hide_index=True,
        )

    st.download_button(
        "Download saved projections",
        data=filtered.to_csv(index=False),
        file_name=file.name,
        mime="text/csv",
    )


@st.fragment(run_every="1h")
def render_player_prediction_dashboard():

    st.title(DASHBOARD_TITLE)

    st.caption("Experimental projections | Not independently validated")

    authorization = get_dashboard_authorization()

    pass

    pass

    pass

    mode = "Upcoming Matchups"

    seasons = sorted(
        SUPPORTED_SEASONS,
        reverse=True,
    )

    first_column, second_column = st.columns(2)

    with first_column:

        season = st.selectbox(
            "Season",
            seasons,
            key="ppd_season",
        )

    try:

        games = load_dashboard_games(
            int(season),
            mode,
        )

    except Exception as exc:

        st.error(
            f"Schedule data unavailable: {exc}"
        )

        return

    if games.empty:

        st.warning(
            "No eligible schedule records "
            "for this selection."
        )

        return

    weeks = get_available_weeks(games)

    if not weeks:

        st.warning("No available weeks.")

        return

    with second_column:

        week = st.selectbox(
            "Week",
            weeks,
            key=f"ppd_week_{mode}_{season}",
        )

    week_games = select_week_games(
        games,
        int(week),
    )

    labels = dict(
        zip(
            week_games["game_id"],
            week_games["matchup_label"],
        )
    )

    game_id = st.selectbox(
        "Matchup",
        list(labels),
        format_func=labels.get,
        key=f"ppd_game_{mode}_{season}_{week}",
    )

    game = select_dashboard_game(
        week_games,
        game_id,
    )

    if mode == "Historical Research":

        st.caption(
            "Completed game. Historical research estimates, not predictions. "
            "Operational use is not authorized; player selection reflects "
            "archived participation."
        )

    else:
        kickoff = game["kickoff_utc"].tz_convert("America/New_York")

        st.caption(
            "Scheduled kickoff: "
            + kickoff.strftime(
                "%b %d, %Y | %I:%M %p %Z"
            )
        )

        pass
        pass

        pass

    position = st.radio(
        "Position",
        POSITIONS,
        horizontal=True,
        key="ppd_position",
    )

    try:

        players = load_dashboard_players(
            int(season),
            game,
            position,
            mode,
        )

    except Exception as exc:

        st.error(
            f"Player selection unavailable: {exc}"
        )

        return

    if mode == "Upcoming Matchups":
        missing_ids = players.attrs.get("missing_identifier_count", 0)
        if missing_ids:
            st.warning(f"{missing_ids} roster entries lack a GSIS ID and cannot be matched.")

    if players.empty:

        st.warning(
            "No player records available "
            "for this matchup and position."
        )

        return

    if mode == "Upcoming Matchups":
        pass  # Hidden frontend display
        browsing_only = players["source_details"].str.startswith(
            "Browsing only:", na=False
        )

        if browsing_only.any():
            st.subheader("Current Roster Browsing")
            st.warning(
                "Roster retrieved after the prediction cutoff. "
                "Player browsing is available; predictions are unavailable."
            )

            browse = players.loc[browsing_only].copy()

            st.dataframe(
                browse[[
                    "player_display_name", "team_normalized",
                    "role", "availability", "confidence"
                ]],
                hide_index=True,
            )

            browse = browse.copy()

            browse["_ui_role_order"] = (
                browse["role"].map({
                    "Projected starter": 0,
                    "Backup": 1,
                    "Unconfirmed role": 2
                }).fillna(3)
            )

            if "depth_rank" in browse.columns:
                browse["_ui_depth_order"] = pd.to_numeric(
                    browse["depth_rank"],
                    errors="coerce"
                ).fillna(999)
            else:
                browse["_ui_depth_order"] = 999

            browse = browse.sort_values(
                [
                    "team_normalized",
                    "_ui_role_order",
                    "_ui_depth_order",
                    "player_display_name"
                ],
                kind="stable"
            )

            labels = dict(zip(
                browse["player_id"],
                browse["player_display_name"].astype(str)
                + " | "
                + browse["team_normalized"].astype(str)
            ))

            selected = st.selectbox(
                "Browse Player",
                list(labels),
                format_func=labels.get,
                key=f"browse_{game_id}_{position}",
            )

            selected_player = browse.loc[
                browse["player_id"].eq(selected)
            ].iloc[0]

            st.subheader(selected_player["player_display_name"])
            st.write("Team:", selected_player["team_normalized"])
            st.write("Position:", position)
            st.write("Role:", selected_player["role"])
            st.write("Availability:", selected_player["availability"])
            st.info("Numerical projections unavailable for this snapshot.")
            return

        unavailable = players.loc[~players["selectable"]]
        if not unavailable.empty:
            pass  # Hidden frontend display
        players = players.loc[players["selectable"]]
        if players.empty:
            st.warning("No selectable players in the game-week roster for this position.")
            return

    players = players.copy()

    if mode == "Upcoming Matchups" and "role" in players.columns:

        starter_mask = players["role"].eq(
            "Projected starter"
        )

        role_options = []

        if starter_mask.any():
            role_options.append("Starters")

        if (~starter_mask).any():
            role_options.append("Backups")

        if role_options:

            selected_role = st.radio(
                "Player role",
                role_options,
                horizontal=True,
                key=f"ppd_role_simple_{game_id}_{position}"
            )

            if selected_role == "Starters":
                players = players.loc[starter_mask].copy()
            else:
                players = players.loc[~starter_mask].copy()

    # Team first, then depth-chart rank.
    players["_ui_role_order"] = (
        players["role"].map({
            "Projected starter": 0,
            "Backup": 1,
            "Unconfirmed role": 2
        }).fillna(3)
        if "role" in players.columns
        else 3
    )

    if "depth_rank" in players.columns:
        players["_ui_depth_order"] = pd.to_numeric(
            players["depth_rank"],
            errors="coerce"
        ).fillna(999)
    else:
        players["_ui_depth_order"] = 999

    players = players.sort_values(
        [
            "team_normalized",
            "_ui_role_order",
            "_ui_depth_order",
            "player_display_name"
        ],
        kind="stable"
    ).reset_index(drop=True)

    player_labels = dict(
        zip(
            players["player_id"],
            players["player_display_name"].astype(str)
            + " | "
            + players["team_normalized"].astype(str)
        )
    )

    player_id = st.selectbox(
        "Player",
        list(player_labels),
        format_func=player_labels.get,
        key=f"ppd_player_{mode}_{game_id}_{position}",
    )

    player = select_dashboard_player(
        players,
        player_id,
    )

    targets_for_mode = get_position_targets(position, mode)
    if mode == "Historical Research":
        target = st.selectbox(
            "Statistical target",
            targets_for_mode,
            format_func=TARGET_LABELS.get,
            key=f"ppd_target_{position}",
        )
        overview_targets = (target,)
    else:
        target = targets_for_mode[0]
        overview_targets = tuple(targets_for_mode)

    st.divider()

    photo_column, details_column = st.columns(
        [1, 5],
        vertical_alignment="center"
    )

    with photo_column:
        from nfl_player_headshots import get_player_headshot

        photo = get_player_headshot(
            str(player["player_id"]),
            int(season)
        )

        if photo is not None:
            st.image(photo, width=120)
        else:
            st.caption("Photo unavailable")

    with details_column:
        st.subheader(
            player["player_display_name"]
        )

        st.caption(
            f'{player["team_normalized"]} | '
            f'{position} | '
            f'{game["matchup_label"]}'
        )

    pass  # Hidden technical display
    if mode == "Upcoming Matchups":
        pass  # Hidden technical display

    if mode == "Historical Research":

        render_historical_estimate(
            int(season),
            game,
            player,
            target,
        )

    else:
        st.subheader("Combined 2026 Statistical Projection")
        pass  # Hidden technical display
        from player_dashboard_config import TARGET_LABELS as stat_labels

        st.subheader("Statistical Predictions")

        selected_stat = st.selectbox(
            "Statistic",
            list(overview_targets),
            format_func=stat_labels.get,
            key=f"nfl_statistic_{game_id}_{position}"
        )

        render_statistical_overview(
            position,
            selected_stat,
            game=game,
            player=player
        )


if __name__ == "__main__":

    st.set_page_config(
        page_title=DASHBOARD_TITLE,
        layout="wide",
    )

    render_player_prediction_dashboard()
