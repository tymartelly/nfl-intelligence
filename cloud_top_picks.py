import pandas as pd
import streamlit as st

from cloud_data import load_history, load_predictions
from top_picks.engine import normalize_target
from top_picks.integration import qualify
from top_picks.snapshot_reader import NBA_COLUMNS, NFL_COLUMNS

# Official NBA team IDs and abbreviations (static reference data).
NBA_TEAM_ABBREVIATIONS = {
    1610612737: "ATL", 1610612738: "BOS", 1610612739: "CLE",
    1610612740: "NOP", 1610612741: "CHI", 1610612742: "DAL",
    1610612743: "DEN", 1610612744: "GSW", 1610612745: "HOU",
    1610612746: "LAC", 1610612747: "LAL", 1610612748: "MIA",
    1610612749: "MIL", 1610612750: "MIN", 1610612751: "BKN",
    1610612752: "NYK", 1610612753: "ORL", 1610612754: "IND",
    1610612755: "PHI", 1610612756: "PHX", 1610612757: "POR",
    1610612758: "SAC", 1610612759: "SAS", 1610612760: "OKC",
    1610612761: "TOR", 1610612762: "UTA", 1610612763: "MEM",
    1610612764: "WAS", 1610612765: "DET", 1610612766: "CHA",
}


# The published NFL export has no revision marker, and the local
# source revision no longer matches it, so NFL Top Picks stay off.
NFL_PROJECTIONS_REVISION_VERIFIED = False


def _prepare_history(sport):
    history = load_history(sport).copy()

    if sport == "NFL":
        history = history.rename(columns={"gameday": "game_date"})
        history["game_date"] = pd.to_datetime(history["game_date"])
        return history

    history = history[history["minutes"] > 0].copy()
    history["team"] = history["team_id"].map(NBA_TEAM_ABBREVIATIONS)
    history["game_date"] = pd.to_datetime(history["game_date"])
    return history


@st.cache_data(ttl=300, show_spinner=False)
def load_cloud_picks():
    """Qualify published projections with the same engine as local Top Picks."""
    now = pd.Timestamp.now(tz="UTC")
    picks = []
    warnings = []

    for sport in ("NFL", "NBA"):
        if sport == "NFL" and not NFL_PROJECTIONS_REVISION_VERIFIED:
            warnings.append(
                "NFL: projection snapshot revision does not match "
                "the current source; NFL Top Picks withheld until "
                "a revision-matched snapshot is published."
            )
            continue

        projections, _ = load_predictions(sport)

        if projections.empty:
            warnings.append(
                f"{sport}: No displayed projections captured yet."
            )
            continue

        projections = projections[
            pd.to_datetime(projections["captured_at"], utc=True) <= now
        ]

        try:
            history = _prepare_history(sport)
        except Exception as exc:
            warnings.append(f"{sport} history: {exc}")
            continue

        columns = NFL_COLUMNS if sport == "NFL" else NBA_COLUMNS

        for record in projections.to_dict("records"):
            try:
                target = normalize_target(record["target"])
                column = columns.get(target)

                if column is None:
                    continue

                start = pd.Timestamp(record["start"])
                game_day = start.tz_convert("America/New_York").date()

                player_history = history[
                    history["player_id"].astype(str).eq(
                        str(record["player_id"])
                    )
                    & (history["game_date"] < pd.Timestamp(game_day))
                ]

                prior = player_history.tail(10).copy()

                if len(prior) != 10:
                    continue

                if not prior["team"].eq(record["team"]).all():
                    continue

                prior = prior.rename(columns={column: "actual"})

                pick = qualify(
                    sport,
                    target,
                    record["projection"],
                    prior,
                    record["game_id"],
                    record["matchup"],
                    record["player_id"],
                    record["player_name"],
                    record["team"],
                    start,
                    record["position"],
                )

                if pick:
                    picks.append(pick)

            except Exception as exc:
                warnings.append(
                    f'{sport} {record.get("player_name")}: {exc}'
                )

    unique = {}

    for pick in picks:
        key = (
            pick["sport"],
            pick["game_id"],
            pick["player_id"],
            pick["target"],
        )
        unique[key] = pick

    return sorted(
        unique.values(),
        key=lambda p: (
            -p["hits"],
            p["start"],
            p["player_name"],
            p["target"],
        ),
    ), warnings
