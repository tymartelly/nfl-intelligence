"""Read-only Streamlit views for locally logged forecast records."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Mapping
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import database

PRELIMINARY_BANNER = (
    "Preliminary: historical source vintages are not verified as "
    "point-in-time. Not betting advice. No market comparison."
)
FORECAST_GENERATION_COMMAND = "python -m prediction_forecast --generate"
EASTERN_TZ = ZoneInfo("America/New_York")

HOLDOUT_BACKTEST_RESULTS = (
    {
        "Model": "Frozen Elo (K=24, H=0, reversion=0.5)",
        "Season": 2025,
        "Games": 271,
        "Brier score": 0.22660584170882714,
        "Log loss": 0.6449695975393369,
    },
    {
        "Model": "Logistic regression (team efficiency, C=0.1)",
        "Season": 2025,
        "Games": 271,
        "Brier score": 0.23486704067034558,
        "Log loss": 0.6608218659391324,
    },
)

REQUIRED_FORECAST_COLUMNS = (
    "forecast_id", "game_id", "issued_at_utc", "kickoff_utc",
    "model_version", "p_home_win", "payload_json",
)
OPTIONAL_FORECAST_COLUMNS = ("feature_cutoff_utc", "snapshot_id", "data_version")
REQUIRED_GRADE_COLUMNS = (
    "forecast_id", "graded_at_utc", "home_win", "brier_score", "log_loss",
)
OPTIONAL_GRADE_COLUMNS = ("calibration_bin",)

FORECAST_COLUMNS = (
    "Game",
    "Kickoff (ET)",
    "Home team",
    "Away team",
    "Home win probability",
    "Away win probability",
    "Issue time (ET)",
    "Model version",
    "Data version",
    "Latest completed week used",
    "Status",
)


def load_forecast_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the forecast log and grading table from the local DuckDB only."""

    with database.get_read_connection() as connection:
        tables = {
            str(row[0])
            for row in connection.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'main'
            """).fetchall()
        }
        forecasts = pd.DataFrame()
        grades = pd.DataFrame()
        if "prediction_forecast_log" in tables:
            forecasts = _select_available(
                connection,
                "prediction_forecast_log",
                REQUIRED_FORECAST_COLUMNS,
                OPTIONAL_FORECAST_COLUMNS,
                "issued_at_utc DESC, forecast_id",
            )
        if "prediction_forecast_grades" in tables:
            grades = _select_available(
                connection,
                "prediction_forecast_grades",
                REQUIRED_GRADE_COLUMNS,
                OPTIONAL_GRADE_COLUMNS,
                "graded_at_utc DESC, forecast_id",
            )
    return forecasts, grades


def _select_available(
    connection: Any,
    table: str,
    required: tuple[str, ...],
    optional: tuple[str, ...],
    order_by: str,
) -> pd.DataFrame:
    """Select existing columns; optional columns absent from the schema are null."""

    actual = {
        str(row[0])
        for row in connection.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema = 'main' AND table_name = ?",
            [table],
        ).fetchall()
    }
    missing = [name for name in required if name not in actual]
    if missing:
        raise ValueError(f"{table} is missing required columns: {missing}")
    present = [*required, *(name for name in optional if name in actual)]
    frame = connection.execute(
        f"SELECT {', '.join(present)} FROM {table} ORDER BY {order_by}"
    ).df()
    for name in optional:
        if name not in frame.columns:
            frame[name] = None
    return frame


def _payload_for(row: Mapping[str, Any]) -> dict[str, Any]:
    """Parse and validate one logged forecast's provenance payload."""

    try:
        payload = json.loads(row["payload_json"])
    except (TypeError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Forecast {row.get('forecast_id', 'unknown')} has invalid JSON."
        ) from error
    if not isinstance(payload, dict):
        raise ValueError(
            f"Forecast {row.get('forecast_id', 'unknown')} payload is not an object."
        )
    return payload


def _timestamp(value: object, *, field_name: str) -> pd.Timestamp:
    """Parse a timezone-aware timestamp or raise a clear local-data error."""

    try:
        parsed = pd.Timestamp(value)
    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Logged {field_name} is not a valid timestamp."
        ) from error
    if pd.isna(parsed):
        raise ValueError(f"Logged {field_name} is not a valid timestamp.")
    if parsed.tzinfo is None:
        raise ValueError(f"Logged {field_name} must include a timezone.")
    return parsed.tz_convert("UTC")


def _team_names(payload: Mapping[str, Any]) -> tuple[str, str]:
    """Return recorded away/home team codes from forecast payload metadata."""

    game = payload.get("game")
    if not isinstance(game, Mapping):
        return "Unavailable", "Unavailable"
    away = game.get("away_team")
    home = game.get("home_team")
    return (
        str(away) if away else "Unavailable",
        str(home) if home else "Unavailable",
    )


def _format_et(value: object, *, field_name: str) -> str:
    """Format an aware timestamp in US Eastern time."""

    parsed = _timestamp(value, field_name=field_name)
    return parsed.tz_convert(EASTERN_TZ).strftime("%Y-%m-%d %I:%M %p ET")


def latest_upcoming_forecasts(
    forecasts: pd.DataFrame,
    *,
    now_utc: datetime | None = None,
) -> pd.DataFrame:
    """Format upcoming games from the most recently issued forecast batch."""

    if forecasts.empty:
        return pd.DataFrame(columns=FORECAST_COLUMNS)
    if "issued_at_utc" not in forecasts or "kickoff_utc" not in forecasts:
        raise ValueError("Forecast log is missing issue or kickoff timestamps.")

    now = pd.Timestamp(now_utc or datetime.now(timezone.utc))
    if now.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware.")
    now = now.tz_convert("UTC")
    issue_times = [
        _timestamp(value, field_name="issued_at_utc")
        for value in forecasts["issued_at_utc"]
    ]
    latest_issue = max(issue_times)

    output: list[dict[str, Any]] = []
    for (_, row), issue_time in zip(forecasts.iterrows(), issue_times):
        if issue_time != latest_issue:
            continue
        kickoff = _timestamp(row["kickoff_utc"], field_name="kickoff_utc")
        if kickoff <= now:
            continue
        payload = _payload_for(row)
        away_team, home_team = _team_names(payload)
        try:
            home_probability = float(row["p_home_win"])
        except (TypeError, ValueError) as error:
            raise ValueError("Forecast home probability is not numeric.") from error
        if not 0 <= home_probability <= 1:
            raise ValueError("Forecast home probability must be in [0, 1].")
        data = payload.get("data")
        if not isinstance(data, Mapping):
            data = {}
        latest_week = data.get("latest_completed_week_used")
        latest_season = data.get("latest_completed_season_used")
        latest_completed = (
            f"{latest_season} Week {latest_week}"
            if latest_season is not None and latest_week is not None
            else "n/a"
        )
        output.append({
            "Game": f"{away_team} @ {home_team}",
            "Kickoff (ET)": _format_et(
                row["kickoff_utc"],
                field_name="kickoff_utc",
            ),
            "Home team": home_team,
            "Away team": away_team,
            "Home win probability": f"{home_probability:.1%}",
            "Away win probability": f"{1 - home_probability:.1%}",
            "Issue time (ET)": _format_et(
                row["issued_at_utc"],
                field_name="issued_at_utc",
            ),
            "Model version": _display_or_unavailable(
                row.get("model_version")
            ),
            "Data version": _display_or_unavailable(
                row.get("data_version") or data.get("version")
            ),
            "Latest completed week used": latest_completed,
            "Status": "Preliminary",
        })
    return pd.DataFrame(output, columns=FORECAST_COLUMNS)


def _display_or_unavailable(value: object) -> str:
    """Render nullable provenance fields without exposing pandas null markers."""

    return "n/a" if value is None or pd.isna(value) else str(value)


def graded_past_forecasts(
    forecasts: pd.DataFrame,
    grades: pd.DataFrame,
    *,
    now_utc: datetime | None = None,
) -> pd.DataFrame:
    """Show graded forecasts only when their recorded kickoff has passed."""

    columns = (
        "Game",
        "Kickoff (ET)",
        "Home win probability",
        "Forecast",
        "Outcome",
        "Result",
        "Brier score",
        "Log loss",
        "Graded at (UTC)",
        "Status",
    )
    if forecasts.empty or grades.empty:
        return pd.DataFrame(columns=columns)
    required_forecast = {
        "forecast_id",
        "game_id",
        "kickoff_utc",
        "p_home_win",
        "payload_json",
    }
    required_grade = {
        "forecast_id",
        "graded_at_utc",
        "home_win",
        "brier_score",
        "log_loss",
    }
    if required_forecast - set(forecasts.columns):
        raise ValueError("Forecast log is missing fields needed for grading.")
    if required_grade - set(grades.columns):
        raise ValueError("Forecast grades are missing required fields.")

    now = pd.Timestamp(now_utc or datetime.now(timezone.utc))
    if now.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware.")
    now = now.tz_convert("UTC")
    merged = forecasts.merge(
        grades,
        on="forecast_id",
        how="inner",
        suffixes=("_forecast", "_grade"),
        validate="one_to_one",
    )
    output: list[dict[str, Any]] = []
    for _, row in merged.iterrows():
        kickoff = _timestamp(row["kickoff_utc"], field_name="kickoff_utc")
        if kickoff > now:
            continue
        try:
            probability = float(row["p_home_win"])
            outcome = int(row["home_win"])
        except (TypeError, ValueError) as error:
            raise ValueError("Forecast grade has invalid probability or outcome.") from error
        if not 0 <= probability <= 1 or outcome not in (0, 1):
            raise ValueError("Forecast grade must contain a binary outcome.")
        payload = _payload_for(row)
        away_team, home_team = _team_names(payload)
        predicted_home = probability >= 0.5
        actual_home = outcome == 1
        output.append({
            "Game": f"{away_team} @ {home_team}",
            "Kickoff (ET)": _format_et(
                row["kickoff_utc"],
                field_name="kickoff_utc",
            ),
            "Home win probability": f"{probability:.1%}",
            "Forecast": "Home win" if predicted_home else "Away win",
            "Outcome": "Home win" if actual_home else "Away win",
            "Result": "Correct" if predicted_home == actual_home else "Incorrect",
            "Brier score": float(row["brier_score"]),
            "Log loss": float(row["log_loss"]),
            "Graded at (UTC)": str(row["graded_at_utc"]),
            "Status": "Preliminary",
        })
    return pd.DataFrame(output, columns=columns)


def render_forecasts_section() -> None:
    """Render local forecast, graded-history, and fixed holdout-score tabs."""

    st.subheader("Forecasts")
    st.warning(PRELIMINARY_BANNER, icon=":material/warning:")
    st.caption(
        "Read-only local research view. Generate forecasts manually in a "
        "terminal; this page never runs the model or calls a network service."
    )
    forecasts, grades = load_forecast_data()
    latest_tab, past_tab, backtest_tab = st.tabs([
        "Latest issued week",
        "Past forecasts",
        "Holdout backtest",
    ])

    with latest_tab:
        if forecasts.empty:
            st.info(
                "No forecasts are logged locally. To generate them manually, "
                f"run `{FORECAST_GENERATION_COMMAND}`. This page does not "
                "generate forecasts."
            )
        else:
            latest = latest_upcoming_forecasts(forecasts)
            if latest.empty:
                st.info(
                    "No upcoming games are in the latest issued forecast week. "
                    f"Run `{FORECAST_GENERATION_COMMAND}` when you want to "
                    "record the next eligible week."
                )
            else:
                st.dataframe(
                    latest,
                    hide_index=True,
                    alt=(
                        "Latest preliminary home and away win probabilities "
                        "with kickoff, model, and data versions"
                    ),
                )

    with past_tab:
        past = graded_past_forecasts(forecasts, grades)
        if past.empty:
            st.info(
                "No graded forecasts are available for games that have been "
                "played."
            )
        else:
            st.dataframe(
                past,
                hide_index=True,
                alt="Played games with forecast probabilities and graded outcomes",
            )

    with backtest_tab:
        st.subheader("2025 held-out backtest scores")
        st.caption(
            "Fixed results from the archived walk-forward report. These scores "
            "are separate from logged forecasts and are not recomputed here."
        )
        st.dataframe(
            pd.DataFrame(HOLDOUT_BACKTEST_RESULTS),
            hide_index=True,
            alt="Archived Brier and log-loss scores for the 2025 holdout season",
        )
