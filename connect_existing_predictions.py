import ast
import shutil
from pathlib import Path

path = Path("player_dashboard_outputs.py")
source = path.read_text(encoding="utf-8-sig")

marker = "    average, observations = _season_average("

start = source.index("def render_statistical_overview(")
before = source[:start]
section = source[start:]

hook = """
    if prediction is not None:
        try:
            import pandas as pd
            from top_picks.projection_store import save_projection

            if (
                int(game["season"]) == 2026
                and pd.Timestamp(game["kickoff_utc"])
                > pd.Timestamp.now(tz="UTC")
                and player.get("selectable", False)
            ):
                save_projection(
                    sport="NFL",
                    game_id=game["game_id"],
                    player_id=player["player_id"],
                    target=target,
                    projection=prediction,
                    player_name=player["player_display_name"],
                    team=player["team_normalized"],
                    position=position,
                    start=game["kickoff_utc"],
                    matchup=game["matchup_label"],
                )
        except Exception as exc:
            st.caption(f"Top Picks capture unavailable: {exc}")

"""

assert section.count(marker) == 1

if "from top_picks.projection_store import save_projection" not in section:
    section = section.replace(marker, hook + marker, 1)

updated = before + section

ast.parse(updated)

backup = path.with_suffix(".top_picks_capture.bak")

if not backup.exists():
    shutil.copy2(path, backup)

path.write_text(updated, encoding="utf-8")

print("=== NFL PROJECTION CONNECTION ===")
print("Existing prediction capture: INSTALLED")
print("Prediction values: UNCHANGED")
print("Additional inference: NONE")
print("Database modifications: NONE")
print("Syntax validation: PASS")
