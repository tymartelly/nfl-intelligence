import streamlit as st

from authorization_decisions import load_decision
from player_chronological_model_status import (
    render_chronological_model_status,
)
from research_monitoring import (
    build_research_monitoring_status,
)

from player_dashboard_provenance import (
    load_dashboard_provenance,
    load_selected_context,
    build_dashboard_readiness,
)


@st.cache_data(ttl=300, show_spinner=False)
def _cached_monitoring_status():

    return build_research_monitoring_status()


OPERATIONAL_REQUIREMENTS = (
    "Independent evaluation on genuine prospective observations "
    "(none have been evaluated yet).",
    "Authenticated pregame source evidence: the nflverse source stack "
    "updates files in place; an external authenticated publication source "
    "is still required for independent operation.",
    "Verified game-day roster participation for the selected game.",
    "Explicit evidence-based operational authorization; the guard "
    "(`require_prediction_authorization`) currently denies all requests.",
)


def render_operational_status():
    """Show shadow and production authorization status without conflating tiers."""

    st.subheader("Upcoming-game estimate status")
    st.info(
        "Experimental prospective-shadow estimates may be generated when "
        "runtime evidence and the shadow authorization decision are satisfied. "
        "They are not independently validated. Operational production remains "
        "unauthorized."
    )

    status = _cached_monitoring_status()

    first, second, third, fourth = st.columns(4)
    first.metric(
        "Model artifacts verified",
        f"{status.get('artifact_hash_matches', 0)}/"
        f"{status['model_artifacts_total']}",
    )
    second.metric(
        "Source datasets current",
        f"{status.get('source_datasets_current', 0)}/"
        f"{status.get('source_datasets_recorded', 0)}",
    )
    third.metric(
        "Snapshots structurally valid / authenticated",
        f"{status.get('prospective_snapshots_structurally_valid', 0)} / "
        f"{status.get('prospective_snapshots_authenticated', 0)}",
    )
    fourth.metric(
        "Prospective outcomes evaluated",
        f"{status.get('prospective_observed_outcomes_evaluated', 0)}",
    )

    decision = load_decision("prospective_shadow_estimation")
    decision_status = (
        "A non-operational shadow decision is recorded."
        if decision["granted"]
        else f'No active shadow decision: {decision["reason"]}.'
    )
    st.caption(
        f"{decision_status} Execution also requires all runtime evidence, "
        "including authenticated observation publication and completion. "
        "Operational production remains unauthorized, and independent "
        "prospective calibration is not established."
    )

    st.caption(
        "Oldest source retrieval: "
        f"{status.get('oldest_source_retrieval_utc', 'unavailable')} UTC. "
        "Historical calibration: "
        f"{status.get('historical_calibration_within_band', 0)}/"
        f"{status.get('historical_calibration_evaluations', 0)} within band "
        "(not independent). Operational prediction: "
        f"{status['operational_prediction_status']}."
    )

    from contextual_model_inference import integration_status

    contextual = integration_status()
    st.caption(
        "Contextual candidate models: "
        f'{contextual["contracts_verified"]} verified contract(s), '
        f'{contextual["contracts_owner_pinned"]} pinned by the recorded shadow decision. '
        + (f'{contextual["pin_reason"]}. ' if contextual["pin_reason"] else "")
        + "A candidate produces an estimate only when it is pinned and every "
        "runtime evidence requirement is met."
    )

    st.markdown("**Current source and roster status (upcoming games)**")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric(
        "Staged sources available",
        f"{status.get('staged_sources_available', 0)}/"
        f"{status.get('staged_sources_checked', 0)}",
    )
    s2.metric(
        "Staged sources verified",
        f"{status.get('staged_sources_verified', 0)}/"
        f"{status.get('staged_sources_checked', 0)}",
    )
    s3.metric(
        "Rosters consistent (active players)",
        f"{status.get('roster_games_consistent_active', 0)}/"
        f"{status.get('roster_games_checked', 0)}",
    )
    s4.metric(
        "Rosters consistent (strict)",
        f"{status.get('roster_games_consistent_strict', 0)}/"
        f"{status.get('roster_games_checked', 0)}",
    )
    st.caption(
        "Archive freshness (the protected database) and staged freshness are "
        "separate. Latest staging: "
        f"{status.get('staged_at_utc', 'not run')}; staged content "
        f"identical to the archive: "
        f"{status.get('staged_sources_archive_identical', 0)}, "
        f"differs: {status.get('staged_sources_archive_content_differs', 0)}, "
        f"no archive copy to compare: "
        f"{status.get('staged_sources_not_comparable', 0)}. Roster "
        "consistency is a weekly-roster check "
        f"(latest week {status.get('roster_latest_week', 'n/a')}), not "
        "confirmed game-day participation. Roster rows without a source "
        f"identifier: {status.get('roster_null_id_records', 0)} (identifier "
        "found in the players master for "
        f"{status.get('roster_null_id_resolved_from_players_master', 0)}). "
        "Strict publication and game-day participation evidence remain "
        "unavailable for operational use. Experimental shadow estimates "
        "remain explicitly unvalidated."
    )

    st.markdown(
        "**Unresolved requirements**\n\n"
        + "\n".join(f"- {item}" for item in OPERATIONAL_REQUIREMENTS)
    )


def render_dashboard_provenance(
    season,
    game,
    player,
    position,
):

    st.subheader("Data Quality and Provenance")

    monitoring = build_research_monitoring_status()
    st.subheader("Research infrastructure health")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Source registry",
        monitoring["source_registry_records"],
    )
    c2.metric(
        "Loadable model artifacts",
        monitoring[
            "model_artifacts_loadable"
        ],
    )
    c3.metric(
        "Calibration rows",
        monitoring[
            "calibration_evaluation_rows"
        ],
    )
    c4.metric(
        "Operational prediction",
        "Disabled",
    )

    render_chronological_model_status()

    st.warning(
        "Research-only environment. Available historical "
        "records do not establish verified pregame availability."
    )

    st.info(
        "Player statistical models remain unavailable. "
        "Eight rolling features have complete local invariance "
        "tests, but source publication, completion, schedule "
        "publication, and historical source-version evidence "
        "has not been authenticated."
    )

    try:

        provenance = load_dashboard_provenance(
            int(season),
            position,
        )

        selected = load_selected_context(
            int(season),
            game,
            player,
        )

        readiness = build_dashboard_readiness()

    except Exception as error:

        st.error(
            f"Provenance inspection unavailable: {error}"
        )

        return

    summary = provenance["summary"]

    st.markdown("#### Feature registry")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Registered features",
        summary["registered_features"],
    )

    c2.metric(
        "Candidate features",
        summary["candidate_features"],
    )

    c3.metric(
        "Approved pregame features",
        summary["approved_pregame_features"],
    )

    c4.metric(
        "Approved training features",
        summary["approved_training_features"],
    )

    st.markdown("#### Temporal evidence")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Verified observation lineage",
        summary["verified_lineage"],
    )

    c2.metric(
        "Verified game completion",
        summary["verified_completion"],
    )

    c3.metric(
        "Verified source publication",
        summary["verified_publication"],
    )

    st.caption(
        "These counts describe the central feature catalog, "
        "not the selected player's individual feature coverage."
    )

    st.markdown("#### Selected player and matchup")

    if selected["context_available"]:

        st.dataframe(
            selected["context"],
            hide_index=True,
            width="stretch",
            alt="Central context for the selected player and matchup",
        )

    else:

        st.info(
            "No exact central context record exists for "
            "this selected player and matchup. This is "
            "expected for unrecorded upcoming games."
        )

    if selected["availability_record_present"]:

        with st.expander("Selected availability record"):

            st.dataframe(
                selected["availability"],
                hide_index=True,
                width="stretch",
                alt="Availability record for the selected player and matchup",
            )

    else:

        st.caption(
            "Selected availability record: MISSING"
        )

    with st.expander("Feature provenance catalog"):

        catalog = provenance["catalog"]

        engines = sorted(
            catalog["source_engine"]
            .dropna()
            .unique()
            .tolist()
        )

        engine = st.selectbox(
            "Source engine",
            ["All engines", *engines],
            key="ppd_provenance_engine",
        )

        visible = catalog

        if engine != "All engines":

            visible = visible.loc[
                visible["source_engine"] == engine
            ]

        search = st.text_input(
            "Search feature names",
            key="ppd_provenance_search",
        )

        if search.strip():

            visible = visible.loc[
                visible["source_feature_name"]
                .fillna("")
                .str.contains(
                    search.strip(),
                    case=False,
                    regex=False,
                )
            ]

        st.caption(
            f"{len(visible):,} matching feature definitions"
        )

        st.dataframe(
            visible,
            hide_index=True,
            width="stretch",
            alt="Central feature provenance catalog",
        )

    with st.expander("Position-specific data quality"):

        quality = provenance["quality"]

        st.caption(
            f"Audit season: {season} | Position: {position}"
        )

        st.caption(
            "Coverage describes the audited historical "
            "population, not verified pregame coverage "
            "for the selected player."
        )

        if quality.empty:

            st.info(
                "No matching position and season "
                "quality audit records."
            )

        else:

            st.dataframe(
                quality,
                hide_index=True,
                width="stretch",
                alt="Central feature quality audit",
            )

    with st.expander("Source manifests and versions"):

        manifests = provenance["manifests"]

        if manifests.empty:

            st.info("Source manifest: MISSING")

        else:

            st.dataframe(
                manifests,
                hide_index=True,
                width="stretch",
                alt="Central source manifests",
            )

        st.caption(
            "Local capture timestamps and fingerprints "
            "do not independently prove original "
            "source publication times."
        )

    st.markdown("#### Operational readiness")

    st.metric(
        "Unresolved operational blockers",
        readiness["unresolved_blockers"],
    )

    st.dataframe(
        readiness["blockers"],
        hide_index=True,
        width="stretch",
        alt="Player model readiness blockers",
    )

    with st.expander("Authorization policy"):

        st.json(readiness["authorization"])

    st.warning(
        "Production readiness: NOT APPROVED. "
        "Real model training, prediction generation "
        "and prediction storage remain disabled."
    )
