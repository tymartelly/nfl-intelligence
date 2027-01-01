"""Research Tools page: descriptive metrics from the local play-by-play archive.

Read-only. Every table comes from ``research_pbp.load_filtered_plays`` (shared
garbage-time filter) and nothing here feeds the frozen Elo model.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from player_usage_dashboard import render_player_usage
import database
import research_metrics as rm
import research_matchup as rmu
import research_pbp
from player_weather_dashboard import render_player_weather
PRELIMINARY_NOTE = (
    "Preliminary: player position labels are the current `player_stats` "
    "values, not verified point-in-time vintages."
)
RANK_NOTE = "Rank 1 = best (best defense = fewest allowed; best offense = most)."


from player_participation_dashboard import render_player_participation
from defensive_matchup_dashboard import render_defensive_matchups
from game_environment_dashboard import render_game_environment

@st.cache_data(show_spinner="Loading archived plays...")
def _load(season: int) -> research_pbp.FilteredPlays:
    return research_pbp.load_filtered_plays(season)


@st.cache_data(show_spinner=False)
def _load_players() -> pd.DataFrame:
    """Player id, display name and position group from the local table."""

    with database.get_read_connection() as connection:
        return connection.execute(
            """
            SELECT player_id,
                   arg_max(player_display_name, season * 100 + COALESCE(week, 0))
                       AS player_name,
                   arg_max(position_group, season * 100 + COALESCE(week, 0))
                       AS position_group
            FROM player_stats
            WHERE player_id IS NOT NULL
            GROUP BY player_id
            """
        ).df()


def _training_plays(year: int) -> pd.DataFrame:
    """Earlier-season plays for the PROE model; fails if columns are absent."""

    try:
        plays = _load(year).plays
    except LookupError as error:
        raise rm.MetricUnavailable(f"No archived plays for {year}.") from error
    absent = [c for c in ("down", "ydstogo") if c not in plays.columns]
    if absent:
        raise rm.MetricUnavailable(
            f"Training season {year} lacks supplemental columns {absent}."
        )
    return plays


def provenance_caption(source: research_pbp.SourceInfo) -> str:
    """One-line source / season / data version label for every table."""

    return (
        f"Source: {source.source} | Season {source.season} | "
        f"Data version {source.data_version} (source {source.source_version}) | "
        f"Retrieved {source.retrieved_at_utc} | Filter {source.filter_version}"
    )


def _with_names(table: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    names = players[["player_id", "player_name"]]
    return table.merge(names, on="player_id", how="left")


def _show(frame: pd.DataFrame, source: research_pbp.SourceInfo) -> None:
    st.dataframe(frame, hide_index=True, width="stretch")
    st.caption(provenance_caption(source))


def _team_table(
    success: pd.DataFrame, cpoe: pd.DataFrame, adot: pd.DataFrame
) -> pd.DataFrame:
    return success.merge(cpoe, on="team", how="outer").merge(
        adot, on="team", how="outer"
    )


def render_research_tools(season: int) -> None:
    """Render the Phase 1 research metrics for ``season``."""

    st.subheader("Research Tools")
    st.info(
        "Descriptive research displays from the local archive only. They do "
        "not feed the forecast model. These are not DVOA or PFF grades."
    )
    try:
        data = _load(int(season))
    except (LookupError, ValueError) as error:
        st.warning(f"No archived play-by-play is available for {season}: {error}")
        return

    plays, source, diag = data.plays, data.source, data.diagnostics
    st.caption(provenance_caption(source))
    if data.supplement_data_version:
        st.caption(
            "Supplemental columns (down, distance, QB hits, ...) from the "
            f"local supplement archive, data version {data.supplement_data_version}."
        )
    st.caption(
        f"{diag.base_plays:,} scrimmage plays; {diag.garbage_time_excluded:,} "
        f"garbage-time plays excluded (Q3-Q4, win probability < 0.10 or > 0.90; "
        f"overtime included); {diag.null_wp_kept:,} plays with null win "
        "probability kept."
    )
    players = _load_players()

    tabs = st.tabs([
        "Success rate",
        "CPOE",
        "aDOT",
        "PROE",
        "WEPA-style",
        "Defense vs position",
        "Pressure proxy",
        "Matchup sheet",
        "Hit-rate sheet",
        "DVOA / PFF Availability",
        "Player Usage",
        "Weather Analysis", "Player Participation", "Defensive Matchups",
            "Game Environment", "Central Feature Engine",
    ])

    with tabs[0]:
        season_table = rm.success_rate_by_season(plays)
        st.caption(
            "Success rate = successful plays / plays with a recorded success "
            "flag. " + RANK_NOTE
        )
        _show(season_table, source)
        with st.expander("Per game"):
            _show(rm.success_rate_by_game(plays), source)

    with tabs[1]:
        st.caption(
            "CPOE = mean `cpoe` over pass attempts with a recorded value. "
            f"QB table requires at least {rm.MIN_QB_DROPBACKS} dropbacks."
        )
        _show(rm.cpoe_by_team(plays), source)
        _show(_with_names(rm.cpoe_by_qb(plays), players), source)

    with tabs[2]:
        st.caption(
            "aDOT = mean `air_yards` over pass attempts with recorded air "
            f"yards. QB table requires at least {rm.MIN_QB_DROPBACKS} dropbacks."
        )
        _show(rm.adot_by_team(plays), source)
        _show(_with_names(rm.adot_by_qb(plays), players), source)

    with tabs[3]:
        _render_proe(season, plays, source, data.missing_optional_columns)

    with tabs[4]:
        weights = rm.load_wepa_weights()
        st.warning(
            f"{weights['label']}. Weights come from "
            "`config/wepa_style_weights.json` and are illustrative, not the "
            "published method."
        )
        st.json(weights["play_weights"])
        _show(rm.wepa_style_by_team(plays, weights), source)

    with tabs[5]:
        st.warning(PRELIMINARY_NOTE)
        st.caption(
            "QB = per dropback; RB/WR/TE = per pass target. Each unit is "
            "compared with the opposing offense's own season mean, then the "
            "defense's average excess is shrunk toward the league average by "
            "n / (n + k) (k: "
            + ", ".join(f"{g} {k:g}" for g, k in rm.POSITION_SHRINKAGE_UNITS.items())
            + "). " + RANK_NOTE
        )
        table, unmapped = rm.defense_vs_position(
            plays, players[["player_id", "position_group"]]
        )
        group = st.segmented_control(
            "Position group", list(rm.POSITION_GROUPS), default="WR",
            key="research_dvp_group",
        ) or "WR"
        _show(table[table["group"] == group], source)
        st.caption(f"{unmapped:,} targets had no position match and are excluded.")

    with tabs[6]:
        st.caption(
            "Pressure proxy (sacks + QB hits): sack rate = sacks / dropbacks; "
            "QB-hit rate = `qb_hit` plays / dropbacks; proxy rate = plays with "
            "a sack or a QB hit / dropbacks (each play counted once). This is "
            "an approximation, not charted pressure."
        )
        if "qb_hit" in data.missing_optional_columns:
            st.warning(
                "QB-hit and proxy rates: N/A. `qb_hit` is not in the local "
                "archive yet."
            )
        _show(rm.pressure_proxy_by_team(plays), source)

    with tabs[7]:
        _render_matchup_sheet(plays, source)

    with tabs[8]:
        _render_hit_rate(plays, players, source)

    with tabs[9]:
        _render_proprietary_availability()

    with tabs[10]:
        render_player_usage(season)

    with tabs[11]:
        render_player_weather(season)   


    with tabs[12]:
        render_player_participation(season)

    with tabs[13]:
        render_defensive_matchups(season)

    with tabs[14]:
        render_game_environment(season)

    with tabs[15]:
        from central_feature_dashboard import render_central_feature_engine
        render_central_feature_engine(season)

def _render_proprietary_availability() -> None:
    """Explain which proprietary grades are unavailable locally."""

    st.info(
        "DVOA and PFF grades are not included in the local archive. "
        "This dashboard does not reproduce, fetch, or estimate those proprietary metrics."
    )
    st.caption(
        "Availability: DVOA — not available; PFF grades — not available. "
        "Only locally computed descriptive metrics are shown elsewhere in this tool."
    )


def _render_matchup_sheet(
    plays: pd.DataFrame, source: research_pbp.SourceInfo
) -> None:
    """Two-team offense-vs-defense sheet computed locally."""

    profile = rmu.team_profile(plays).set_index("team")
    teams = sorted(profile.index)
    left, right = st.columns(2)
    away = left.selectbox("Team A", teams, index=0, key="research_mu_a")
    home = right.selectbox(
        "Team B", teams, index=min(1, len(teams) - 1), key="research_mu_b"
    )
    st.caption(
        "Computed locally from the archive, not copied from any site. "
        f"Ranks are among {len(teams)} teams. "
        "Performance ranks use the direction appropriate to each metric. "
        "Descriptive ranks indicate statistical ordering, not overall quality. "
        "Run share = rush attempts / (rush attempts + QB dropbacks)."
    )
    rows = [
        ("Success rate", "success_rate", True),
        ("EPA per play", "epa_per_play", True),
        ("WEPA-style (not the published WEPA)", "wepa_style", True),
        ("CPOE", "cpoe", True),
        ("aDOT", "adot", None),
        ("Sack rate", "sack_rate", None),
        ("Run share", "run_share", None),
    ]

    def cell(team: str, prefix: str, key: str) -> tuple[object, object]:
        column = f"{prefix}_{key}"
        value = profile.at[team, column] if column in profile.columns else None
        rank = profile.at[team, f"{column}_rank"] if f"{column}_rank" in profile.columns else None
        return value, rank

    def fmt(value: object, rank: object) -> str:
        if value is None or pd.isna(value):
            return "N/A"
        text = f"{float(value):.3f}"
        return text if rank is None or pd.isna(rank) else f"{text} (#{int(rank)})"

    for first, second in ((away, home), (home, away)):
        st.markdown(f"**{first} offense vs {second} defense**")
        table = pd.DataFrame([
            {
                "Metric": label,
                f"{first} offense": fmt(*cell(first, "off", key)),
                f"{second} defense": fmt(*cell(second, "def", key)),
            }
            for label, key, _ in rows
        ])
        st.dataframe(table, hide_index=True, width="stretch")
    st.caption(
        "aDOT ranks are descriptive: offensive aDOT ranks highest to lowest "
        "and defensive aDOT allowed ranks lowest to highest. "
        "Run share is descriptive and unranked. "
        + provenance_caption(source)
    )
    for team in (away, home):
        for side in ("offense", "defense"):
            zones = rmu.zone_table(plays, team, side)
            with st.expander(
                f"{team} {side} target zones ({zones.attrs['attempts']:,} attempts "
                "with recorded location and air yards)"
            ):
                shares = zones.set_index("depth")[
                    [f"{loc}_share" for loc in rmu.LOCATIONS]
                ].rename(columns=lambda c: c.replace("_share", ""))
                st.dataframe(shares.style.format("{:.1%}"), width="stretch")
                st.caption(
                    "Share of the team's attempts by `pass_location` and "
                    "`air_yards` depth. " + provenance_caption(source)
                )


def _render_hit_rate(
    plays: pd.DataFrame, players: pd.DataFrame, source: research_pbp.SourceInfo
) -> None:
    """Consistency sheet against a user-typed line (no betting data)."""

    st.caption(
        "Enter your own line; nothing is fetched. A game clears the line when "
        "the value is strictly greater (a push does not count). Values come "
        "from plays kept by the shared garbage-time filter, so they can be "
        "lower than box-score totals."
    )
    stat = st.selectbox("Stat", list(rmu.STATS), key="research_hr_stat")
    names = players.set_index("player_id")["player_name"].to_dict()
    ids = rmu.player_options(plays, stat)
    if not ids:
        st.info("No players with recorded plays for this stat.")
        return
    player = st.selectbox(
        "Player", ids, format_func=lambda pid: names.get(pid, pid),
        key="research_hr_player",
    )
    line_col, games_col = st.columns(2)
    line = line_col.number_input("Line (yards)", value=50.0, step=0.5, key="research_hr_line")
    last_n = int(games_col.number_input(
        "Last N games", min_value=1, max_value=18, value=5, key="research_hr_n"
    ))
    games, summary = rmu.hit_rate(plays, player, stat, float(line), last_n)
    if not summary["games"]:
        st.info("No games for this player and stat.")
        return
    st.metric(
        "Cleared the line",
        f"{summary['cleared']} of {summary['games']} games",
        f"{summary['rate']:.0%}",
    )
    st.dataframe(
        games.rename(columns={"value": "yards", "cleared": f"over {line:g}"}),
        hide_index=True, width="stretch",
    )
    st.caption(provenance_caption(source))


def _render_proe(
    season: int,
    plays: pd.DataFrame,
    source: research_pbp.SourceInfo,
    missing: tuple[str, ...],
) -> None:
    st.caption(
        "PROE = actual dropback rate minus the rate expected from a logistic "
        "model on down, distance, score differential and time, trained only "
        "on earlier seasons."
    )
    needed = [c for c in ("down", "ydstogo") if c not in plays.columns]
    if needed:
        st.warning(
            f"PROE: N/A. Required columns {needed} are not in the local "
            "archive yet. Run `python -m pbp_supplement_archive --season YYYY` "
            "for each season (one network request per season) to enable it."
        )
        return
    try:
        table, seasons = rm.build_proe(
            season, plays, lambda year: _training_plays(year)
        )
    except rm.MetricUnavailable as error:
        st.warning(f"PROE: N/A. {error}")
        return
    st.caption(f"Trained on seasons {seasons[0]}-{seasons[-1]}.")
    _show(table, source)

def _render_proprietary_availability() -> None:
    """Explain proprietary metric availability."""

    st.subheader("DVOA and PFF Availability")

    st.warning(
        "Official DVOA and PFF grades are not available "
        "in the local DuckDB archive."
    )

    st.markdown(
        """
        ### DVOA
        - Proprietary metric associated with FTN.
        - Official values require authorized data access.
        - Locally calculated EPA and WEPA-style metrics are not DVOA.

        ### PFF Grades
        - Proprietary player and team grades.
        - Official grades require authorized access.
        - Locally calculated statistics are not PFF grades.
        """
    )

    st.caption(
        "No proprietary data has been downloaded or imported "
        "by this research tool."
    )
