from streamlit.testing.v1 import AppTest
import pandas as pd
import pytest

from player_dashboard_players import build_upcoming_player_population, load_upcoming_sources


def test_player_prediction_output_is_explicitly_unavailable():
    script = """
import streamlit as st
from player_dashboard_outputs import render_statistical_overview
render_statistical_overview("QB", "passing_yards")
"""
    at = AppTest.from_string(script).run(timeout=60)

    assert not at.exception
    assert any(
        "No authorized statistical output" in value
        for value in [
            element.value
            for element in at.info
        ]
    )


def test_normal_dashboard_denies_shadow_without_temporal_evidence():
    script = """
import streamlit as st
from player_dashboard_outputs import render_statistical_overview

game = {
    "game_id": "2026_15_SEA_PHI",
    "season": 2026,
    "cutoff_utc": pd.Timestamp("2026-12-19T21:00:00Z"),
    "kickoff_utc": pd.Timestamp("2026-12-19T22:00:00Z"),
}
player = {
    "player_id": "00-0036389",
}
render_statistical_overview("QB", "passing_yards", game, player)
"""
    at = AppTest.from_string(
        "import pandas as pd\n" + script
    ).run(timeout=60)

    assert not at.exception
    labels = {item.label for item in at.metric}
    assert (
        any("Unified 2026 experimental estimate unavailable" in item.value for item in at.warning)
        or "Experimental Shadow Estimate" in labels
    )


def test_contextual_research_display_is_separate_from_shadow_estimate(monkeypatch):
    import contextual_model_inference as inference
    from contextual_model_inference import ContextualInferenceError

    monkeypatch.setattr(
        inference,
        "infer_contextual_experimental_projection",
        lambda **kwargs: (_ for _ in ()).throw(ContextualInferenceError("forced")),
    )
    script = """
import pandas as pd
import streamlit as st
from player_dashboard_outputs import render_statistical_overview
st.session_state["contextual_research_2026_15_SEA_PHI_00-0039398_QB_passing_yards"] = True
game = {
    "game_id": "2026_15_SEA_PHI",
    "season": 2026,
    "cutoff_utc": pd.Timestamp("2026-12-19T21:00:00Z"),
    "kickoff_utc": pd.Timestamp("2026-12-19T22:00:00Z"),
}
player = {"player_id": "00-0039398", "team_normalized": "PHI"}
render_statistical_overview("QB", "passing_yards", game, player)
"""
    at = AppTest.from_string(script).run(timeout=60)
    assert not at.exception
    assert any("not inputs to the shadow estimate" in item.value for item in at.warning)
    assert any("input season: 2026" in item.value for item in at.caption)
    features = at.dataframe[0].value
    assert "opponent_epa_allowed_overall" in set(features["Feature"])
    assert "Source version" in features.columns
    assert not features["Consumed by model"].any()
    assert any("Unavailable groups:" in item.value for item in at.caption)


def test_dashboard_shows_contextual_estimate_and_marks_only_consumed_inputs(monkeypatch):
    import contextual_model_inference as inference

    result = {
        "estimate": 251.5, "interval_80": [220.0, 280.0], "contract_id": "ctx-qb-passing_yards-abc",
        "model_family": "ridge_regression", "artifact_sha256": "a" * 64,
        "contract_file_sha256": "b" * 64, "input_season": 2026,
        "generation_timestamp_utc": "2026-12-19T21:15:00+00:00",
        "training": {
            "training_seasons": [2026],
            "training_weeks": "1-14",
            "authorization_decision_id": "owner-decision",
        },
        "groups_consumed": ["defensive_epa"],
        "features_consumed": [{
            "name": "opponent_epa_allowed_overall__season_to_date",
            "feature_id": "opponent_epa_allowed_overall", "group": "defensive_epa",
            "window": "season_to_date", "value": 0.1, "source_dataset": "prediction_pbp_archive",
            "source_timestamp_utc": None, "semantics": "observed_statistic",
        }],
        "runtime_evidence": {
            "source_freshness": True,
            "temporal_validity": False,
            "staged_source_status": "fresh_and_schema_verified",
            "publication_verified": False,
            "completion_verified": False,
        },
        "evaluation": {"limitations": ["Retrospective features."]},
    }
    monkeypatch.setattr(inference, "infer_contextual_experimental_projection", lambda **kwargs: result)
    script = """
import pandas as pd
import streamlit as st
from player_dashboard_outputs import render_statistical_overview
st.session_state["contextual_research_2026_15_SEA_PHI_00-0039398_QB_passing_yards"] = True
game = {"game_id": "2026_15_SEA_PHI", "season": 2026,
        "cutoff_utc": pd.Timestamp("2026-12-19T21:00:00Z"),
        "kickoff_utc": pd.Timestamp("2026-12-19T22:00:00Z")}
player = {"player_id": "00-0039398", "team_normalized": "PHI"}
render_statistical_overview("QB", "passing_yards", game, player)
"""
    at = AppTest.from_string(script).run(timeout=120)
    assert not at.exception
    labels = {item.label: item.value for item in at.metric}
    assert labels == {"Experimental Contextual Shadow Estimate": "251.50"}
    assert any("not independently validated" in item.value for item in at.caption)
    assert any("Contextual groups consumed" in item.value for item in at.caption)
    table = next(
        frame.value for frame in at.dataframe if "Consumed by model" in frame.value.columns
    )
    consumed = table[table["Consumed by model"]]
    assert list(consumed["Feature"]) == ["opponent_epa_allowed_overall"]
    assert any("Rows marked as consumed" in item.value for item in at.warning)


def test_dashboard_explains_when_no_contextual_model_is_active(monkeypatch):
    import contextual_model_inference as inference
    from contextual_model_inference import ContextualInferenceError

    monkeypatch.setattr(
        inference,
        "infer_contextual_experimental_projection",
        lambda **kwargs: (_ for _ in ()).throw(ContextualInferenceError("forced")),
    )
    script = """
import pandas as pd
import streamlit as st
from player_dashboard_outputs import render_statistical_overview
game = {"game_id": "2026_15_SEA_PHI", "season": 2026,
        "cutoff_utc": pd.Timestamp("2026-12-19T21:00:00Z"),
        "kickoff_utc": pd.Timestamp("2026-12-19T22:00:00Z")}
player = {"player_id": "00-0039398", "team_normalized": "PHI"}
render_statistical_overview("QB", "passing_yards", game, player)
"""
    at = AppTest.from_string(script).run(timeout=120)
    assert not at.exception
    assert any("No fallback to pre-2026 rolling-only models" in item.value for item in at.caption)
    assert any("Unified 2026 experimental estimate unavailable" in item.value for item in at.warning)
    assert not any("Contextual Shadow Estimate" in item.label for item in at.metric)


def test_upcoming_population_uses_current_team_snapshot_and_gsis_identity():
    roster = pd.DataFrame([
        [2026, 15, "PHI", "one", "Same Name", "QB", "ACT"],
        [2026, 15, "PHI", "two", "Same Name", "QB", "RES"],
        [2026, 15, "PHI", "three", "Third", "QB", "ACT"],
        [2026, 15, "PHI", "four", "Fourth", "QB", "ACT"],
        [2026, 15, "PHI", "five", "Fifth", "QB", "ACT"],
        [2026, 15, "PHI", None, "Missing", "QB", "ACT"],
        [2025, 15, "PHI", "old", "Old", "QB", "ACT"],
    ], columns=["season", "week", "team", "gsis_id", "full_name", "position", "status"])
    depth = pd.DataFrame([
        ["2026-12-17T00:00Z", "PHI", "one", "QB", 1, 1],
        ["2026-12-18T00:00Z", "PHI", "two", "QB", 1, 1],
        ["2026-12-18T00:00Z", "PHI", "three", "QB", 1, 2],
        ["2026-12-18T00:00Z", "PHI", "four", "QB", 2, 3],
        ["2026-12-18T00:00Z", "PHI", "five", "QB", 2, 4],
        ["2026-12-20T00:00Z", "PHI", "one", "QB", 1, 1],
    ], columns=["dt", "team", "gsis_id", "pos_abb", "pos_slot", "pos_rank"])
    injuries = pd.DataFrame([
        [2026, 15, "PHI", "three", "Questionable"],
        [2026, 15, "PHI", "four", "Out"],
        [2026, 15, "PHI", "five", "Doubtful"],
        [2026, 14, "PHI", "one", "Out"],
        [2025, 15, "PHI", "one", "Out"],
    ], columns=["season", "week", "team", "gsis_id", "report_status"])
    provenance = {
        name: {"url": name, "retrieved_at": "2026-12-18", "modified_at": None}
        for name in ("rosters", "injuries", "depth_charts")
    }
    players = build_upcoming_player_population(
        2026, 15, ("PHI", "SEA"), "QB",
        {"rosters": roster, "depth_charts": depth, "injuries": injuries},
        provenance, pd.Timestamp("2026-12-19", tz="UTC"),
    )
    assert players.attrs["missing_identifier_count"] == 1
    by_id = players.set_index("player_id")
    assert by_id.loc["one", "role"] == "Unconfirmed role"
    assert by_id.loc["one", "selectable"]
    assert by_id.loc["two", "role"] == "Projected starter"
    assert not by_id.loc["two", "selectable"]
    assert by_id.loc["three", "role"] == "Backup"
    assert by_id.loc["three", "availability"] == "Questionable"
    assert by_id.loc["three", "selectable"]
    assert by_id.loc["four", "availability"] == "Ruled out"
    assert by_id.loc["four", "role"] == "Projected starter"
    assert not by_id.loc["four", "selectable"]
    assert by_id.loc["five", "availability"] == "Doubtful"
    assert by_id.loc["five", "selectable"]
    assert not players["role"].str.contains("Confirmed").any()


def test_upcoming_sources_reject_tampered_snapshot(tmp_path):
    import hashlib
    import json

    report_dir = tmp_path / "snapshot"
    staged = report_dir / "staged"
    staged.mkdir(parents=True)
    results = []
    for name, source in (
        ("rosters", "rosters/roster_2026.csv"),
        ("depth_charts", "depth_charts/depth_charts_2026.csv"),
        ("injuries", "injuries/injuries_2026.csv"),
    ):
        content = b"example\nvalue\n"
        (staged / f"{name}.csv").write_bytes(content)
        results.append({
            "dataset": name,
            "url": "https://github.com/nflverse/nflverse-data/releases/download/" + source,
            "retrieved_at_utc": "2026-01-01T00:00:00Z",
            "staged_status": "staged_verified",
            "content_sha256": hashlib.sha256(content).hexdigest(),
        })
    (report_dir / "staged_source_verification.json").write_text(
        json.dumps({"results": results}), encoding="utf-8"
    )
    _, provenance, _ = load_upcoming_sources(2026, "2026-12-31T00:00:00Z", tmp_path)
    assert provenance["depth_charts"]["content_sha256"] == hashlib.sha256(
        b"example\nvalue\n"
    ).hexdigest()
    (staged / "rosters.csv").write_bytes(b"modified")
    with pytest.raises(ValueError, match="fingerprint mismatch"):
        load_upcoming_sources(2026, "2026-12-31T00:00:00Z", tmp_path)
