import streamlit as st

from dashboard_shared_components import (
    render_research_notice,
    render_source_scope_notice,
    render_cache_controls,
    render_integrated_research_summary,
)

from individual_player_config import (
    DASHBOARD_TITLE,
    DASHBOARD_SECTIONS,
    POSITIONS,
    get_position_metrics,
    get_individual_analysis_policy,
)

from individual_player_directory import (
    load_player_directory,
    select_directory_player,
    load_player_career_profile,
)

from individual_player_performance import (
    load_individual_game_logs,
    summarize_individual_performance,
    summarize_season_performance,
    build_rolling_performance,
)



from individual_player_usage import (
    render_individual_usage,
)

from individual_player_consistency import (
    render_individual_consistency,
)

from individual_player_opponents import (
    render_individual_opponents,
)



from individual_player_environment import (
    render_individual_environment,
)

from individual_player_availability import (
    render_individual_availability,
)



from individual_player_comparisons import (
    render_individual_comparisons,
)

from individual_player_provenance import (
    render_individual_provenance,
)


from dashboard_research_cache import (
    cached_player_directory,
    cached_player_profile,
    cached_player_game_logs,
)


def render_individual_player_analysis():

    st.title(DASHBOARD_TITLE)

    st.caption(
        "Career research | Historical performance | "
        "Player development"
    )

    render_research_notice()

    render_source_scope_notice()

    render_cache_controls("ipa")

    controls = st.columns([1, 2])

    with controls[0]:

        position = st.selectbox(
            "Position",
            POSITIONS,
            key="ipa_position",
        )

    with controls[1]:

        search = st.text_input(
            "Search players",
            key="ipa_search",
            placeholder="Player name or player ID",
        )

    try:

        directory = cached_player_directory(
            position=position,
            search=search,
        )

    except Exception as error:

        st.error(
            f"Player directory unavailable: {error}"
        )

        return

    if directory.empty:

        st.info("No matching player records.")

        return

    labels = dict(zip(
        directory["player_id"],
        directory["player_label"],
    ))

    player_id = st.selectbox(
        "Player",
        directory["player_id"].tolist(),
        format_func=lambda value: labels[value],
        key=f"ipa_player_{position}",
    )

    try:

        player = select_directory_player(
            directory,
            player_id,
        )

        profile = cached_player_profile(
            player_id,
        )

    except Exception as error:

        st.error(
            f"Career profile unavailable: {error}"
        )

        return

    st.divider()

    st.subheader(
        player["player_display_name"]
    )

    st.caption(
        f"{position} | Latest recorded team: "
        f"{player['latest_recorded_team']}"
    )

    st.caption(
        "Latest recorded team does not establish "
        "current roster membership."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Career games (all recorded positions)",
        profile["recorded_games"],
    )

    c2.metric(
        "Recorded seasons",
        profile["recorded_seasons"],
    )

    c3.metric(
        "Recorded teams",
        profile["recorded_teams"],
    )

    season_selection = st.selectbox(
        "Research season",
        [
            "All recorded seasons",
            *profile["available_seasons"],
        ],
        key=f"ipa_season_{player_id}",
    )

    season = (
        None
        if season_selection == "All recorded seasons"
        else int(season_selection)
    )

    try:

        logs = cached_player_game_logs(
            player_id,
            position,
            season,
        )

    except Exception as error:

        st.error(
            f"Historical game logs unavailable: {error}"
        )

        return

    tabs = st.tabs(
        DASHBOARD_SECTIONS,
        on_change="rerun",
    )

    if tabs[0].open:
        with tabs[0]:

            st.subheader("Recorded career history")

            st.dataframe(
                profile["history"],
                hide_index=True,
                width="stretch",
            )

            st.caption(
                "Career coverage is limited to the "
                "available local archive."
            )

            st.subheader("Season performance")

            season_summary = (
                summarize_season_performance(
                    logs,
                    position,
                )
            )

            if season_summary.empty:

                st.info(
                    "No matching season performance records."
                )

            else:

                st.dataframe(
                    season_summary,
                    hide_index=True,
                    width="stretch",
                )

    if tabs[1].open:
        with tabs[1]:

            st.subheader("Historical performance trends")

            if logs.empty:

                st.info("No recorded game logs.")

            else:

                metric = st.selectbox(
                    "Performance metric",
                    get_position_metrics(position),
                    format_func=lambda value:
                        value.replace("_", " ").title(),
                    key=f"ipa_metric_{position}",
                )

                summary = summarize_individual_performance(
                    logs,
                    position,
                )

                selected_summary = summary.loc[
                    summary["Metric"] == metric
                ].iloc[0]

                c1, c2, c3, c4 = st.columns(4)

                def display(value):

                    if value is None or value != value:
                        return "N/A"

                    return f"{value:,.2f}"

                c1.metric(
                    "Historical mean",
                    display(selected_summary["Mean"]),
                )

                c2.metric(
                    "Historical median",
                    display(selected_summary["Median"]),
                )

                c3.metric(
                    "Standard deviation",
                    display(
                        selected_summary[
                            "Standard deviation"
                        ]
                    ),
                )

                c4.metric(
                    "Valid observations",
                    int(
                        selected_summary[
                            "Valid observations"
                        ]
                    ),
                )

                rolling = build_rolling_performance(
                    logs,
                    position,
                    metric,
                )

                if not rolling.empty:

                    chart = rolling.set_index(
                        "reference_kickoff_utc"
                    )

                    st.line_chart(
                        chart[[
                            metric,
                            "last_3_mean",
                            "last_5_mean",
                            "last_8_mean",
                        ]]
                    )

                    with st.expander(
                        "Rolling observation counts"
                    ):

                        st.dataframe(
                            rolling,
                            hide_index=True,
                            width="stretch",
                        )

                st.caption(
                    "Rolling averages include the displayed "
                    "game, reset each season, and are "
                    "descriptive rather than predictive."
                )

                st.subheader("Recorded game log")

                display_columns = [
                    "season",
                    "week",
                    "game_id",
                    "team_normalized",
                    "opponent_team",
                    "home_away",
                    *get_position_metrics(position),
                ]

                st.dataframe(
                    logs[display_columns].iloc[::-1],
                    hide_index=True,
                    width="stretch",
                )

    if tabs[2].open:
        with tabs[2]:

            render_individual_usage(
                logs,
                position,
            )

    if tabs[3].open:
        with tabs[3]:

            render_individual_consistency(
                logs,
                position,
            )

    if tabs[4].open:
        with tabs[4]:

            render_individual_opponents(
                logs,
                position,
            )

    if tabs[5].open:
        with tabs[5]:

            render_individual_environment(
                logs,
                position,
            )

    if tabs[6].open:
        with tabs[6]:

            render_individual_availability(
                logs,
                position,
            )

    if tabs[7].open:
        with tabs[7]:

            render_individual_comparisons(
                logs,
                position,
            )

    if tabs[8].open:
        with tabs[8]:

            render_individual_provenance(
                logs,
                position,
            )

            st.divider()



            render_integrated_research_summary(
                player_id,
                position,
                season=season,
                key_prefix="ipa_integrated",
            )

            st.json(
                get_individual_analysis_policy()
            )


if __name__ == "__main__":

    st.set_page_config(
        page_title=DASHBOARD_TITLE,
        layout="wide",
    )

    render_individual_player_analysis()
