import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent / "cloud_serving"


@st.cache_data(show_spinner=False, ttl=60)
def read_json(filename, modified):
    return json.loads(
        (ROOT / filename).read_text(encoding="utf-8-sig")
    )


@st.cache_data(show_spinner=False, ttl=60)
def read_parquet(filename, modified):
    return pd.read_parquet(ROOT / filename)


def load_predictions(sport):
    filename = f"{sport.lower()}.json"
    path = ROOT / filename

    payload = read_json(filename, path.stat().st_mtime_ns)

    if payload.get("complete") is not True:
        raise RuntimeError("Incomplete prediction snapshot.")

    frame = pd.DataFrame(payload["records"])

    if not frame.empty:
        frame["start"] = pd.to_datetime(
            frame["start"], utc=True
        )

        frame = frame[
            frame["start"] > pd.Timestamp.now(tz="UTC")
        ].copy()

    return frame, payload["published_at"]


def load_history(sport):
    filename = f"{sport.lower()}_history.parquet"
    path = ROOT / filename

    return read_parquet(filename, path.stat().st_mtime_ns)


def load_schedule(sport):
    filename = f"{sport.lower()}_schedule.parquet"
    path = ROOT / filename

    return read_parquet(filename, path.stat().st_mtime_ns)


def load_coverage():
    filename = "history_coverage.json"
    path = ROOT / filename

    return read_json(filename, path.stat().st_mtime_ns)
