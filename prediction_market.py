"""Source-separated market quotes and fee-aware research comparisons."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
from typing import Any, Mapping, Sequence
from urllib.parse import quote

import requests

KALSHI_API_BASE = "https://api.elections.kalshi.com/trade-api/v2"
KALSHI_GENERAL_TAKER_RATE = Decimal("0.07")
FANDUEL_PREDICTS_FEE_RATE: Decimal | None = None


def _price(value: object, field: str) -> float | None:
    """Validate a dollar-probability quote in the inclusive [0, 1] range."""

    if value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field} must be a probability-dollar value.") from error
    if not 0 <= result <= 1:
        raise ValueError(f"{field} must be between zero and one.")
    return result


def _timestamp(value: object, field: str) -> datetime:
    """Parse a timezone-aware timestamp and normalize it to UTC."""

    if not isinstance(value, str):
        raise TypeError(f"{field} must be a timezone-aware ISO timestamp.")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"{field} must be a valid ISO timestamp.") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone.")
    return parsed.astimezone(timezone.utc)


def midpoint(bid: object, ask: object) -> float | None:
    """Return a bid/ask midpoint only when both sides are recorded and valid."""

    bid_value = _price(bid, "bid")
    ask_value = _price(ask, "ask")
    if bid_value is None or ask_value is None:
        return None
    if bid_value > ask_value:
        raise ValueError("A market bid cannot exceed its ask.")
    return (bid_value + ask_value) / 2


def no_vig_home_probability(
    home_yes_bid: object,
    home_yes_ask: object,
    away_yes_bid: object,
    away_yes_ask: object,
) -> float | None:
    """Normalize both team-contract midpoints to remove their overround."""

    home_mid = midpoint(home_yes_bid, home_yes_ask)
    away_mid = midpoint(away_yes_bid, away_yes_ask)
    if home_mid is None or away_mid is None:
        return None
    total = home_mid + away_mid
    return home_mid / total if total > 0 else None


def last_snapshot_before_cutoff(
    snapshots: Sequence[Mapping[str, Any]],
    cutoff_utc: object,
) -> Mapping[str, Any] | None:
    """Select the latest forecast-cutoff quote without using closing data."""

    cutoff = _timestamp(
        str(cutoff_utc),
        "feature_cutoff_utc",
    ) if not isinstance(cutoff_utc, datetime) else cutoff_utc.astimezone(
        timezone.utc
    )
    eligible = []
    for snapshot in snapshots:
        if snapshot.get("snapshot_kind") != "forecast_cutoff":
            continue
        timestamp = _timestamp(snapshot.get("quote_ts_utc"), "quote_ts_utc")
        if timestamp <= cutoff:
            eligible.append((timestamp, snapshot))
    return max(eligible, key=lambda item: item[0])[1] if eligible else None


def last_candle_before_cutoff(
    candles: Sequence[Mapping[str, Any]],
    cutoff_utc: object,
) -> Mapping[str, Any] | None:
    """Select the latest historical candle ending no later than cutoff."""

    cutoff = _timestamp(
        str(cutoff_utc),
        "feature_cutoff_utc",
    ) if not isinstance(cutoff_utc, datetime) else cutoff_utc.astimezone(
        timezone.utc
    )
    eligible = []
    for candle in candles:
        end_timestamp = candle.get("end_period_ts")
        if isinstance(end_timestamp, str):
            try:
                candle_time = _timestamp(end_timestamp, "end_period_ts")
            except ValueError:
                continue
        else:
            try:
                candle_time = datetime.fromtimestamp(
                    int(end_timestamp),
                    tz=timezone.utc,
                )
            except (TypeError, ValueError, OSError):
                continue
        if candle_time <= cutoff:
            eligible.append((candle_time, candle))
    return max(eligible, key=lambda item: item[0])[1] if eligible else None


def kalshi_fee(
    contracts: int,
    price: object,
    *,
    fee_rate: Decimal | str | float,
    multiplier: Decimal | str | float = Decimal("1"),
) -> Decimal:
    """Calculate a configured Kalshi fee, rounded up to the nearest cent."""

    if (
        isinstance(contracts, bool)
        or not isinstance(contracts, int)
        or contracts <= 0
    ):
        raise ValueError("contracts must be a positive integer.")
    price_value = _price(price, "price")
    if price_value is None:
        raise ValueError("A contract price is required.")
    rate = Decimal(str(fee_rate))
    contract_multiplier = Decimal(str(multiplier))
    if rate < 0 or contract_multiplier <= 0:
        raise ValueError("Fee rate must be non-negative and multiplier positive.")
    raw_fee = (
        rate
        * Decimal(contracts)
        * Decimal(str(price_value))
        * (Decimal("1") - Decimal(str(price_value)))
        * contract_multiplier
    )
    return raw_fee.quantize(Decimal("0.01"), rounding=ROUND_CEILING)


def edge_threshold_status(
    edge: float,
    *,
    fee: float | None,
    calibration_bound: float | None,
    half_spread: float | None = None,
    measured_against_midpoint: bool = False,
) -> dict[str, Any]:
    """Apply configured costs; executable-side edges count spread only once."""

    if fee is None or calibration_bound is None:
        return {
            "status": "unavailable",
            "edge": edge,
            "gross_edge": edge,
            "threshold": None,
            "reason": (
                "Fees are unverified or the calibration bound is unavailable; "
                "gross edge only, with no fee-adjusted conclusion."
            ),
        }
    if fee < 0 or calibration_bound < 0:
        raise ValueError("Fee and calibration bounds cannot be negative.")
    spread_cost = 0.0
    if measured_against_midpoint:
        if half_spread is None or half_spread < 0:
            return {
                "status": "unavailable",
                "edge": edge,
                "threshold": None,
                "reason": "A valid half-spread is required for midpoint edge.",
            }
        spread_cost = half_spread
    threshold = fee + spread_cost + calibration_bound
    return {
        "status": "no edge" if abs(edge) <= threshold else "threshold crossed",
        "edge": edge,
        "gross_edge": edge,
        "threshold": threshold,
        "fee": fee,
        "half_spread": spread_cost,
        "calibration_bound": calibration_bound,
    }


def validate_manual_fanduel_snapshot(
    snapshot: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate user-entered FanDuel Predicts data without scraping."""

    required = {
        "game_id",
        "market_description",
        "home_team_side",
        "quote_ts_utc",
        "entered_by",
        "snapshot_kind",
    }
    missing = required - set(snapshot)
    if missing:
        raise ValueError(
            f"Manual FanDuel Predicts entry is missing: {sorted(missing)}"
        )
    if snapshot.get("source", "fanduel_predicts") != "fanduel_predicts":
        raise ValueError("Manual entries must use the fanduel_predicts source.")
    if snapshot["snapshot_kind"] != "forecast_cutoff":
        raise ValueError(
            "Only forecast-cutoff quotes belong in market snapshots; "
            "closing quotes are grading-only."
        )
    quote_ts = _timestamp(snapshot["quote_ts_utc"], "quote_ts_utc")
    if not str(snapshot["entered_by"]).strip():
        raise ValueError("entered_by cannot be empty.")
    if not str(snapshot["home_team_side"]).strip():
        raise ValueError("home_team_side cannot be empty.")
    validated = dict(snapshot)
    validated["source"] = "fanduel_predicts"
    validated["quote_ts_utc"] = quote_ts.isoformat()
    for field in (
        "yes_bid",
        "yes_ask",
        "no_bid",
        "no_ask",
    ):
        validated[field] = _price(snapshot.get(field), field)
    for field in (
        "yes_bid_size",
        "yes_ask_size",
        "no_bid_size",
        "no_ask_size",
    ):
        value = snapshot.get(field)
        if value is not None and float(value) < 0:
            raise ValueError(f"{field} cannot be negative.")
    # FanDuel Predicts fees intentionally remain unconfigured.
    validated["fee_rate"] = None
    return validated


def validate_closing_quote_for_grade(
    quote: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate a close quote for immutable grading payloads only."""

    required = {
        "forecast_id",
        "source",
        "quote_ts_utc",
        "home_team_side",
    }
    missing = required - set(quote)
    if missing:
        raise ValueError(
            f"Closing quote is missing: {sorted(missing)}"
        )
    if quote["source"] not in {"kalshi", "fanduel_predicts"}:
        raise ValueError("Unsupported closing-quote source.")
    if not str(quote["home_team_side"]).strip():
        raise ValueError("home_team_side cannot be empty.")
    parsed_at = _timestamp(quote["quote_ts_utc"], "quote_ts_utc")
    validated = dict(quote)
    validated["snapshot_kind"] = "close"
    validated["quote_ts_utc"] = parsed_at.isoformat()
    for field in ("yes_bid", "yes_ask", "no_bid", "no_ask"):
        validated[field] = _price(quote.get(field), field)
    validated["storage_target"] = "prediction_forecast_grades"
    return validated


class KalshiMarketProvider:
    """Small public-API client; callers supply verified game/ticker mappings."""

    def __init__(
        self,
        base_url: str = KALSHI_API_BASE,
        timeout_seconds: float = 10.0,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive.")
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def fetch_market(self, ticker: str) -> dict[str, Any]:
        """Fetch one public current market quote for a mapped ticker."""

        if not isinstance(ticker, str) or not ticker.strip():
            raise ValueError("A Kalshi market ticker is required.")
        url = f"{self.base_url}/markets/{quote(ticker, safe='')}"
        response = requests.get(url, timeout=self.timeout_seconds)
        response.raise_for_status()
        body = response.json()
        market = body.get("market", body)
        retrieved_at = datetime.now(timezone.utc).isoformat()
        quote_timestamp = market.get("quote_ts_utc") or retrieved_at
        return {
            "source": "kalshi",
            "market_ticker": ticker,
            "quote_ts_utc": _timestamp(
                quote_timestamp,
                "quote_ts_utc",
            ).isoformat(),
            "retrieved_at_utc": retrieved_at,
            "snapshot_kind": "forecast_cutoff",
            "yes_bid": _price(
                market.get("yes_bid_dollars"),
                "yes_bid_dollars",
            ),
            "yes_ask": _price(
                market.get("yes_ask_dollars"),
                "yes_ask_dollars",
            ),
            "no_bid": _price(
                market.get("no_bid_dollars"),
                "no_bid_dollars",
            ),
            "no_ask": _price(
                market.get("no_ask_dollars"),
                "no_ask_dollars",
            ),
            "yes_bid_size": market.get("yes_bid_size_fp"),
            "yes_ask_size": market.get("yes_ask_size_fp"),
            "no_bid_size": market.get("no_bid_size_fp"),
            "no_ask_size": market.get("no_ask_size_fp"),
            "last_price": _price(
                market.get("last_price_dollars"),
                "last_price_dollars",
            ),
            "volume": market.get("volume_fp"),
            "open_interest": market.get("open_interest_fp"),
            "payload": body,
        }

    def fetch_historical_candles(
        self,
        series_ticker: str,
        market_ticker: str,
        start_ts: int,
        end_ts: int,
        period_interval: int = 1,
    ) -> list[dict[str, Any]]:
        """Fetch historical Kalshi candles without substituting closing quotes."""

        if not series_ticker.strip() or not market_ticker.strip():
            raise ValueError("Kalshi series and market tickers are required.")
        if start_ts < 0 or end_ts <= start_ts:
            raise ValueError("A valid increasing Unix time range is required.")
        if period_interval not in {1, 60, 1440}:
            raise ValueError("Unsupported Kalshi candlestick interval.")
        url = (
            f"{self.base_url}/series/{quote(series_ticker, safe='')}"
            f"/markets/{quote(market_ticker, safe='')}/candlesticks"
        )
        response = requests.get(
            url,
            params={
                "period_interval": period_interval,
                "start_ts": start_ts,
                "end_ts": end_ts,
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        body = response.json()
        candles = body.get("candlesticks")
        if not isinstance(candles, list):
            raise ValueError("Kalshi response did not contain candlesticks.")
        return candles
