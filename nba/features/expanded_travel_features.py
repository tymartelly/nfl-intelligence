import json
import hashlib
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path("data/nba/reports")
OUT = ROOT / "nba19_travel"
OUT.mkdir(parents=True, exist_ok=True)

SEASON = "2026-27"

# Approximate home arena coordinates and
# elevation in meters. Neutral venues require
# separate verification.

VENUES = {
    "ATL": (33.7573, -84.3963, 320),
    "BOS": (42.3662, -71.0621, 5),
    "BKN": (40.6826, -73.9754, 12),
    "CHA": (35.2251, -80.8392, 230),
    "CHI": (41.8807, -87.6742, 181),
    "CLE": (41.4965, -81.6882, 200),
    "DAL": (32.7905, -96.8103, 130),
    "DEN": (39.7487, -105.0077, 1609),
    "DET": (42.3411, -83.0553, 183),
    "GSW": (37.7680, -122.3877, 5),
    "HOU": (29.7508, -95.3621, 13),
    "IND": (39.7640, -86.1555, 218),
    "LAC": (33.9457, -118.3435, 30),
    "LAL": (34.0430, -118.2673, 90),
    "MEM": (35.1382, -90.0506, 78),
    "MIA": (25.7814, -80.1870, 2),
    "MIL": (43.0451, -87.9172, 188),
    "MIN": (44.9795, -93.2760, 253),
    "NOP": (29.9490, -90.0821, 2),
    "NYK": (40.7505, -73.9934, 10),
    "OKC": (35.4634, -97.5151, 366),
    "ORL": (28.5392, -81.3839, 30),
    "PHI": (39.9012, -75.1720, 5),
    "PHX": (33.4457, -112.0712, 331),
    "POR": (45.5316, -122.6668, 15),
    "SAC": (38.5802, -121.4997, 9),
    "SAS": (29.4270, -98.4375, 198),
    "TOR": (43.6435, -79.3791, 76),
    "UTA": (40.7683, -111.9011, 1288),
    "WAS": (38.8981, -77.0209, 15),
}

def fingerprint(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest().upper()

def distance_km(a, b):

    lat1, lon1 = np.radians(a[:2])
    lat2, lon2 = np.radians(b[:2])

    h = (
        np.sin((lat2-lat1)/2)**2
        + np.cos(lat1)*np.cos(lat2)
        * np.sin((lon2-lon1)/2)**2
    )

    return float(
        6371 * 2 * np.arcsin(
            np.sqrt(np.clip(h, 0, 1))
        )
    )

working = json.loads(
    (ROOT / "nba13_working_database.json")
    .read_text(encoding="utf-8-sig")
)

database = Path(working["database"])
before = fingerprint(database)

assert before == working["database_sha256"].upper()

with duckdb.connect(
    str(database), read_only=True
) as conn:

    teams = conn.execute("""
        SELECT team_id, abbreviation
        FROM nba_teams
    """).df()

    schedule = conn.execute("""
        SELECT
            season,
            game_id,
            game_date,
            scheduled_tipoff_utc,
            home_team_id,
            away_team_id,
            game_status,
            retrieved_at
        FROM nba_schedule
        WHERE season = '2026-27'
          AND game_id LIKE '00226%'
        ORDER BY scheduled_tipoff_utc
    """).df()

assert len(teams) == 30

team_codes = dict(zip(
    teams["team_id"],
    teams["abbreviation"],
))

assert set(team_codes.values()) == set(VENUES)

assert not schedule.duplicated("game_id").any()

schedule["game_date"] = pd.to_datetime(
    schedule["game_date"]
).dt.normalize()

schedule["scheduled_tipoff_utc"] = pd.to_datetime(
    schedule["scheduled_tipoff_utc"],
    utc=True,
)

rows = []

for game in schedule.itertuples(index=False):

    for team, opponent, home in [
        (
            game.home_team_id,
            game.away_team_id,
            True,
        ),
        (
            game.away_team_id,
            game.home_team_id,
            False,
        ),
    ]:

        rows.append({
            "season": SEASON,
            "game_id": game.game_id,
            "game_date": game.game_date,
            "tipoff": game.scheduled_tipoff_utc,
            "team_id": team,
            "opponent_id": opponent,
            "is_home": home,
            "game_status": game.game_status,
            "assumed_venue": team_codes[
                game.home_team_id
            ],
        })

games = pd.DataFrame(rows)

history = games[
    games["game_status"].eq(3)
].copy()

results = []

for candidate in games.itertuples(index=False):

    prior = history[
        history["team_id"].eq(candidate.team_id)
        & history["game_date"].lt(
            candidate.game_date
        )
    ].sort_values("tipoff")

    venue = VENUES[candidate.assumed_venue]

    result = {
        "season": SEASON,
        "game_id": candidate.game_id,
        "team_id": candidate.team_id,
        "game_date": candidate.game_date,
        "v2_travel_is_home":
            int(candidate.is_home),
        "v2_venue_elevation_m":
            venue[2],
        "v2_high_altitude":
            int(venue[2] >= 1200),
        "v2_travel_latest_history_date":
            pd.NaT,
        "v2_travel_distance_km":
            np.nan,
        "v2_elevation_change_m":
            np.nan,
        "v2_travel_distance_last7_km":
            np.nan,
        "v2_schedule_rest_days":
            np.nan,
        "v2_schedule_back_to_back":
            np.nan,
        "v2_schedule_third_in_four":
            np.nan,
        "v2_schedule_fourth_in_six":
            np.nan,
    }

    if not prior.empty:

        last = prior.iloc[-1]

        previous_venue = VENUES[
            last["assumed_venue"]
        ]

        days = (
            candidate.game_date
            - last["game_date"]
        ).days

        result.update({
            "v2_travel_latest_history_date":
                last["game_date"],
            "v2_travel_distance_km":
                distance_km(
                    previous_venue, venue
                ),
            "v2_elevation_change_m":
                venue[2] - previous_venue[2],
            "v2_schedule_rest_days":
                max(days - 1, 0),
            "v2_schedule_back_to_back":
                int(days == 1),
            "v2_schedule_third_in_four":
                int(
                    prior["game_date"].ge(
                        candidate.game_date
                        - pd.Timedelta(days=3)
                    ).sum() >= 2
                ),
            "v2_schedule_fourth_in_six":
                int(
                    prior["game_date"].ge(
                        candidate.game_date
                        - pd.Timedelta(days=5)
                    ).sum() >= 3
                ),
        })

        recent = prior[
            prior["game_date"].ge(
                candidate.game_date
                - pd.Timedelta(days=7)
            )
        ]

        locations = [
            VENUES[v]
            for v in recent["assumed_venue"]
        ] + [venue]

        if len(locations) >= 2:

            result[
                "v2_travel_distance_last7_km"
            ] = sum(
                distance_km(a, b)
                for a, b in zip(
                    locations[:-1],
                    locations[1:],
                )
            )

    results.append(result)

travel = pd.DataFrame(results)

assert not travel.duplicated([
    "game_id", "team_id"
]).any()

violations = (
    travel[
        "v2_travel_latest_history_date"
    ].notna()
    & travel[
        "v2_travel_latest_history_date"
    ].ge(travel["game_date"])
).sum()

assert violations == 0

historical = travel.merge(
    history[["game_id", "team_id"]],
    on=["game_id", "team_id"],
    validate="one_to_one",
)

historical.to_csv(
    OUT / "historical_travel_features.csv",
    index=False,
)

travel.to_csv(
    OUT / "schedule_travel_research.csv",
    index=False,
)

assert fingerprint(database) == before

summary = {
    "status": "TRAVEL_CONTEXT_RECONSTRUCTED",
    "season": SEASON,
    "teams": len(teams),
    "schedule_games": len(schedule),
    "historical_team_games": len(historical),
    "travel_features": len([
        c for c in travel.columns
        if c.startswith("v2_")
        and "latest" not in c
    ]),
    "travel_distance_coverage_pct": round(
        100 * historical[
            "v2_travel_distance_km"
        ].notna().mean(), 2
    ),
    "chronological_violations":
        int(violations),
    "actual_travel_itineraries_verified": False,
    "neutral_venues_verified": False,
    "prospective_inference_approved": False,
    "database_unchanged": True,
    "model_training_performed": False,
    "strict_training_approved": False,
}

(OUT / "report.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8",
)

print("\n===== TRAVEL CONTEXT RESULTS =====")
print(json.dumps(summary, indent=2))

