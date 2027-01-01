import plotly.express as px
import streamlit as st
import pandas as pd
from simulation.engine import SimulationEngine
from simulation.box_score import (
    format_box_score,
    box_score_to_csv,
    box_score_to_json,
)
from simulation.statistics import StatisticsAccumulator
from simulation.experiment import (
    run_statistical_experiment,
    statistical_experiment_csv,
    statistical_experiment_json,
)


def render_simulation_experiment() -> None:
    st.subheader("Statistical Simulation")
    st.caption(
        "Synthetic Monte Carlo experiment — independent of selected NFL teams"
    )
    iterations = st.selectbox("Simulation Iterations", [1000, 5000, 10000, 25000], index=2, key="lab_iterations")
    seed = st.number_input("Random Seed", min_value=0, value=42, step=1, key="lab_seed")
    config = (int(iterations), int(seed))
    if st.button("Run Simulation", type="primary", key="lab_run"):
        samples, metadata = run_statistical_experiment(*config)
        st.session_state["lab_results"] = (config, samples, metadata)
    saved = st.session_state.get("lab_results")
    if saved is not None and len(saved) == 3 and saved[0] == config:
        results = saved[1]
        metadata = saved[2]
        summary = metadata["summary"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Mean", f"{summary['mean']:.2f}")
        c2.metric("Median", f"{summary['median']:.2f}")
        c3.metric(
            "Standard deviation",
            f"{summary['standard_deviation']:.2f}",
        )
        c4.metric("Simulations", f"{len(results):,}")
        c5, c6 = st.columns(2)
        c5.metric(
            "Monte Carlo standard error",
            f"{summary['monte_carlo_standard_error_of_mean']:.3f}",
        )
        interval = summary["mean_95_percent_monte_carlo_interval"]
        c6.metric(
            "95% mean sampling interval",
            f"{interval[0]:.2f} to {interval[1]:.2f}",
        )
        percentile_rows = pd.DataFrame([
            {
                "Percentile": percentile.upper(),
                "Synthetic value": value,
            }
            for percentile, value in summary["percentiles"].items()
        ])
        st.dataframe(
            percentile_rows,
            hide_index=True,
            alt="Synthetic distribution percentile values",
        )
        fig = px.histogram(
            x=results,
            nbins=40,
            template="plotly_dark",
            title="Synthetic distribution",
        )
        st.plotly_chart(
            fig,
            width="stretch",
            alt="Distribution of synthetic normal simulation draws",
        )
        st.caption(
            f"Seed: {metadata['random_seed']} · "
            f"Model: {metadata['model_version']} · "
            f"Software: {metadata['software_version']} · "
            "Monte Carlo precision is not real-world predictive accuracy."
        )
        export_left, export_right = st.columns(2)
        with export_left:
            st.download_button(
                "Download synthetic samples CSV",
                data=statistical_experiment_csv(results),
                file_name=f"synthetic_experiment_seed_{seed}.csv",
                mime="text/csv",
            )
        with export_right:
            st.download_button(
                "Download experiment metadata JSON",
                data=statistical_experiment_json(metadata),
                file_name=f"synthetic_experiment_seed_{seed}.json",
                mime="application/json",
            )
    elif saved is not None:
        st.info("Settings changed. Run the simulation again.")


def render_synthetic_game():
    """Render the synthetic football simulation interface."""

    st.subheader("Football Simulation Engine")

    st.caption(
        "Educational simulation using fictional teams "
        "and synthetic player statistics."
    )

    seed = st.number_input(
        "Simulation Seed",
        min_value=0,
        max_value=999999,
        value=42,
        step=1,
        key="football_simulation_seed"
    )

    if st.session_state.get("last_simulation_seed") != int(seed):
        st.session_state.pop("synthetic_game", None)
        st.session_state["last_simulation_seed"] = int(seed)

    if st.button(
        "Simulate Game",
        type="primary",
        width="stretch",
        key="run_synthetic_game"
    ):

        with st.spinner("Simulating football game..."):

            engine = SimulationEngine(seed=int(seed))

            st.session_state["synthetic_game"] = (
                engine.simulate_game()
            )

    game = st.session_state.get("synthetic_game")

    if game is None:
        return

    st.divider()

    away_col, center_col, home_col = st.columns(
        [2, 1, 2]
    )

    with away_col:
        st.metric(game.away.team, game.away.score)

    with center_col:
        st.markdown("### FINAL")

        if game.overtime:
            st.caption("Overtime")

    with home_col:
        st.metric(game.home.team, game.home.score)

    st.divider()

    passing_tab, rushing_tab, receiving_tab, totals_tab = (
        st.tabs([
            "Passing",
            "Rushing",
            "Receiving",
            "Team Totals"
        ])
    )

    categories = [
        (
            passing_tab,
            "passing_attempts",
            {
                "name": "Player",
                "completions": "CMP",
                "passing_attempts": "ATT",
                "passing_yards": "YDS",
                "passing_tds": "TD",
                "interceptions": "INT"
            }
        ),
        (
            rushing_tab,
            "carries",
            {
                "name": "Player",
                "carries": "CAR",
                "rushing_yards": "YDS",
                "rushing_tds": "TD"
            }
        ),
        (
            receiving_tab,
            "targets",
            {
                "name": "Player",
                "receptions": "REC",
                "targets": "TGT",
                "receiving_yards": "YDS",
                "receiving_tds": "TD"
            }
        )
    ]

    for tab, activity_field, columns in categories:

        with tab:

            left, right = st.columns(2)

            for container, team in [
                (left, game.away),
                (right, game.home)
            ]:

                with container:

                    st.markdown(f"#### {team.team}")

                    rows = [
                        {
                            label: getattr(player, field)
                            for field, label in columns.items()
                        }
                        for player in team.players
                        if getattr(player, activity_field) > 0
                    ]

                    st.dataframe(
                        pd.DataFrame(
                            rows,
                            columns=list(columns.values())
                        ),
                        hide_index=True,
                        width="stretch",
                        alt=f"Synthetic {team.team} {activity_field} statistics",
                    )

    with totals_tab:

        away_totals = StatisticsAccumulator.team_totals(
            game.away
        )

        home_totals = StatisticsAccumulator.team_totals(
            game.home
        )

        metrics = {
            "passing_yards": "Passing Yards",
            "rushing_yards": "Rushing Yards",
            "total_offensive_yards": "Total Yards",
            "passing_tds": "Passing TDs",
            "rushing_tds": "Rushing TDs",
            "turnovers": "Turnovers",
            "punts": "Punts",
            "score": "Final Score"
        }

        comparison = pd.DataFrame([
            {
                "Statistic": label,
                game.away.team: away_totals[field],
                game.home.team: home_totals[field]
            }
            for field, label in metrics.items()
        ])

        st.dataframe(
            comparison,
            hide_index=True,
            width="stretch",
            alt="Synthetic team statistics comparison",
        )

    with st.expander("Full Text Box Score"):
        st.code(
            format_box_score(game),
            language=None
        )

    st.subheader("Export Results")

    export_left, export_middle, export_right = st.columns(3)

    with export_left:
        st.download_button(
            "Download Box Score",
            data=format_box_score(game),
            file_name="synthetic_box_score.txt",
            mime="text/plain"
        )

    with export_right:
        st.download_button(
            "Download JSON",
            data=box_score_to_json(game),
            file_name="synthetic_box_score.json",
            mime="application/json"
        )
    with export_middle:
        st.download_button(
            "Download CSV",
            data=box_score_to_csv(game),
            file_name="synthetic_box_score.csv",
            mime="text/csv",
        )



def render_simulation_lab():
    """Render synthetic football and statistical experiments only."""

    section = st.segmented_control(
        "Research activity",
        ["Statistical Experiment", "Football Simulation"],
        default="Statistical Experiment",
        key="research_lab_activity",
        persist_state="session",
    )
    if section == "Statistical Experiment":
        render_simulation_experiment()
    else:
        render_synthetic_game()

