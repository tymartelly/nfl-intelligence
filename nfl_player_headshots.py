
from pathlib import Path
from io import BytesIO

import streamlit as st
import nflreadpy as nfl
import requests
from PIL import Image


@st.cache_data(ttl=3600, show_spinner=False)
def load_headshot_roster(season):
    return nfl.load_rosters(int(season)).to_pandas()


@st.cache_data(ttl=3600, show_spinner=False)
def get_player_headshot(player_id, season=2026):

    player_id = str(player_id)

    cache = Path("data/player_headshots")
    cache.mkdir(parents=True, exist_ok=True)

    safe_id = "".join(
        c for c in player_id
        if c.isalnum() or c == "-"
    )

    if not safe_id:
        return None

    target = cache / f"{safe_id}.png"

    if target.exists():
        try:
            with Image.open(target) as image:
                image.verify()
            return target.read_bytes()
        except Exception:
            pass

    try:
        roster = load_headshot_roster(season)

        matches = roster.loc[
            roster["gsis_id"].astype(str).eq(player_id)
        ]

        if matches.empty:
            return None

        urls = []

        if "headshot_url" in matches.columns:
            urls.extend(
                str(url)
                for url in matches["headshot_url"].dropna()
                if str(url).startswith("https://")
            )

        if "espn_id" in matches.columns:
            for value in matches["espn_id"].dropna():
                espn_id = str(value).split(".")[0]

                if espn_id.isdigit():
                    urls.append(
                        "https://a.espncdn.com/i/headshots/"
                        f"nfl/players/full/{espn_id}.png"
                    )

        for url in dict.fromkeys(urls):
            try:
                response = requests.get(
                    url,
                    timeout=8,
                    headers={"User-Agent": "Mozilla/5.0"}
                )

                response.raise_for_status()

                with Image.open(
                    BytesIO(response.content)
                ) as image:

                    image = image.convert("RGBA")
                    image.thumbnail((400, 400))
                    image.save(target, format="PNG")

                return target.read_bytes()

            except Exception:
                continue

    except Exception:
        return None

    return None
