"""Tests for source-separated market inputs and probability calculations."""

from datetime import datetime, timezone
from decimal import Decimal

import pytest

from prediction_market import (
    KALSHI_GENERAL_TAKER_RATE,
    edge_threshold_status,
    kalshi_fee,
    last_candle_before_cutoff,
    last_snapshot_before_cutoff,
    no_vig_home_probability,
    validate_closing_quote_for_grade,
    validate_manual_fanduel_snapshot,
)


def test_two_team_midpoints_remove_overround():
    probability = no_vig_home_probability(
        0.55,
        0.59,
        0.45,
        0.49,
    )

    assert probability == pytest.approx(0.57 / (0.57 + 0.47))
    assert no_vig_home_probability(0.55, None, 0.45, 0.49) is None


def test_kalshi_fee_rounds_up_and_maker_rate_is_explicit():
    assert str(KALSHI_GENERAL_TAKER_RATE) == "0.07"
    assert kalshi_fee(1, 0.5, fee_rate="0.07") == Decimal("0.02")
    assert kalshi_fee(2, 0.5, fee_rate="0.0175") == Decimal("0.01")
    with pytest.raises(ValueError, match="positive integer"):
        kalshi_fee(0, 0.5, fee_rate="0.07")


def test_cutoff_selection_excludes_future_quotes_and_closing_snapshots():
    snapshots = [
        {
            "snapshot_kind": "forecast_cutoff",
            "quote_ts_utc": "2026-09-10T12:00:00+00:00",
            "id": "early",
        },
        {
            "snapshot_kind": "forecast_cutoff",
            "quote_ts_utc": "2026-09-10T13:00:00+00:00",
            "id": "at-cutoff",
        },
        {
            "snapshot_kind": "forecast_cutoff",
            "quote_ts_utc": "2026-09-10T13:00:01+00:00",
            "id": "late",
        },
        {
            "snapshot_kind": "close",
            "quote_ts_utc": "2026-09-10T14:00:00+00:00",
            "id": "close",
        },
    ]
    candles = [
        {
            "end_period_ts": int(
                datetime(2026, 9, 10, 12, 0, tzinfo=timezone.utc).timestamp()
            ),
            "id": "early",
        },
        {
            "end_period_ts": int(
                datetime(2026, 9, 10, 13, 0, tzinfo=timezone.utc).timestamp()
            ),
            "id": "at-cutoff",
        },
        {
            "end_period_ts": int(
                datetime(2026, 9, 10, 13, 0, 1, tzinfo=timezone.utc).timestamp()
            ),
            "id": "late",
        },
    ]
    cutoff = datetime(2026, 9, 10, 13, 0, tzinfo=timezone.utc)

    assert last_snapshot_before_cutoff(snapshots, cutoff)["id"] == "at-cutoff"
    assert last_candle_before_cutoff(candles, cutoff)["id"] == "at-cutoff"


def test_fanduel_predicts_manual_entry_keeps_fee_unconfigured():
    quote = validate_manual_fanduel_snapshot({
        "game_id": "game",
        "market_description": "Home team wins",
        "home_team_side": "yes",
        "yes_bid": 0.52,
        "yes_ask": 0.55,
        "no_bid": 0.44,
        "no_ask": 0.47,
        "yes_bid_size": 100,
        "yes_ask_size": 80,
        "no_bid_size": 90,
        "no_ask_size": 75,
        "quote_ts_utc": "2026-09-10T13:00:00+00:00",
        "entered_by": "researcher",
        "snapshot_kind": "forecast_cutoff",
    })

    assert quote["source"] == "fanduel_predicts"
    assert quote["fee_rate"] is None
    assert quote["yes_ask"] == 0.55


def test_closing_quote_is_grade_only():
    quote = validate_closing_quote_for_grade({
        "forecast_id": "forecast-1",
        "source": "kalshi",
        "home_team_side": "yes",
        "quote_ts_utc": "2026-09-10T18:00:00+00:00",
        "yes_bid": 0.51,
        "yes_ask": 0.53,
        "no_bid": 0.47,
        "no_ask": 0.49,
    })

    assert quote["snapshot_kind"] == "close"
    assert quote["storage_target"] == "prediction_forecast_grades"
    with pytest.raises(ValueError, match="closing quotes are grading-only"):
        validate_manual_fanduel_snapshot({
            "game_id": "game",
            "market_description": "Home team wins",
            "home_team_side": "yes",
            "quote_ts_utc": "2026-09-10T18:00:00+00:00",
            "entered_by": "researcher",
            "snapshot_kind": "close",
        })


def test_unverified_fees_only_allow_gross_edge_label():
    result = edge_threshold_status(
        0.04,
        fee=None,
        calibration_bound=0.02,
    )

    assert result["status"] == "unavailable"
    assert result["gross_edge"] == pytest.approx(0.04)
    assert "gross edge only" in result["reason"]


def test_edge_threshold_counts_spread_once_for_executable_prices():
    executable = edge_threshold_status(
        0.04,
        fee=0.01,
        calibration_bound=0.02,
        half_spread=0.08,
        measured_against_midpoint=False,
    )
    midpoint_edge = edge_threshold_status(
        0.04,
        fee=0.01,
        calibration_bound=0.02,
        half_spread=0.02,
        measured_against_midpoint=True,
    )

    assert executable["threshold"] == pytest.approx(0.03)
    assert executable["status"] == "threshold crossed"
    assert midpoint_edge["threshold"] == pytest.approx(0.05)
    assert midpoint_edge["status"] == "no edge"
    assert edge_threshold_status(
        0.04,
        fee=None,
        calibration_bound=0.02,
    )["status"] == "unavailable"
