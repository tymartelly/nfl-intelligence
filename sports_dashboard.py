import pandas as pd
import streamlit as st

from game_center import get_game_weeks, get_weekly_games


def render_game_card(away, home, date, away_logo, home_logo):

    with st.container(border=True):

        left, middle, right = st.columns(
            [2, 1, 2],
            vertical_alignment="center"
        )

        with left:
            st.image(away_logo, width=65)
            st.markdown(f"**{away}**")

        with middle:
            st.markdown("**@**")

        with right:
            st.image(home_logo, width=65)
            st.markdown(f"**{home}**")

        st.caption(date)


def render_nfl_games():

    st.subheader("NFL Upcoming Games")

    try:
        weeks = get_game_weeks(2026)

        frames = []

        for week in weeks:

            frame = get_weekly_games(
                2026, int(week)
            ).copy()

            if not frame.empty:
                frame["week"] = int(week)
                frames.append(frame)

        if not frames:
            st.info("No NFL schedule available.")
            return

        games = pd.concat(
            frames, ignore_index=True
        ).drop_duplicates("game_id")

        kickoff = pd.to_datetime(
            games["gameday"].astype(str)
            + " "
            + games["gametime"].astype(str),
            errors="coerce"
        ).dt.tz_localize(
            "America/New_York",
            ambiguous="NaT",
            nonexistent="NaT"
        )

        games["_kickoff"] = kickoff

        now = pd.Timestamp.now(
            tz="America/New_York"
        )

        games = games[
            games["_kickoff"].gt(now)
            & games["home_score"].isna()
            & games["away_score"].isna()
        ].sort_values("_kickoff")

        if games.empty:
            st.info("No upcoming NFL games in the schedule.")
            return

        weeks = sorted(games["week"].unique())

        week = st.selectbox(
            "NFL Week",
            weeks,
            format_func=lambda x: f"Week {x}",
            key="sports_dashboard_nfl_week"
        )

        games = games[
            games["week"].eq(week)
        ]

        for start in range(0, len(games), 3):

            columns = st.columns(3)

            for column, (_, game) in zip(
                columns,
                games.iloc[start:start+3].iterrows()
            ):

                away = str(game["away_team"])
                home = str(game["home_team"])

                base = (
                    "https://a.espncdn.com/i/teamlogos/"
                    "nfl/500/"
                )

                aliases = {
                    "LA": "lar",
                    "WSH": "wsh"
                }

                away_code = aliases.get(
                    away, away.lower()
                )

                home_code = aliases.get(
                    home, home.lower()
                )

                with column:

                    render_game_card(
                        away,
                        home,
                        game["_kickoff"].strftime(
                            "%a, %b %d | %I:%M %p ET"
                        ),
                        base + away_code + ".png",
                        base + home_code + ".png"
                    )

    except Exception as exc:
        st.warning(f"NFL schedule unavailable: {exc}")


def render_nba_games():

    st.subheader("NBA Upcoming Games")

    try:
        from nba.unified_dashboard import get_schedule
        from nba.research_dashboard import team_directory

        games, snapshot = get_schedule()

        now = pd.Timestamp.now(tz="UTC")

        today = now.tz_convert(
            "America/New_York"
        ).date()

        tomorrow = today + pd.Timedelta(days=1)

        dates = pd.to_datetime(
            games["game_date"]
        ).dt.date

        games = games[
            dates.isin([today, tomorrow])
            & games["status"].eq(1)
            & games["tipoff"].gt(now)
        ].sort_values("tipoff")

        if games.empty:
            st.info("No upcoming NBA games today or tomorrow.")
            return

        directory = team_directory()

        team_ids = directory.set_index(
            "abbreviation"
        )["team_id"].to_dict()

        period = st.radio(
            "NBA Schedule",
            ["Today", "Tomorrow"],
            horizontal=True,
            key="sports_dashboard_nba_day"
        )

        selected_date = (
            today if period == "Today"
            else tomorrow
        )

        games = games[
            pd.to_datetime(
                games["game_date"]
            ).dt.date.eq(selected_date)
        ]

        if games.empty:
            st.info(f"No upcoming NBA games {period.lower()}.")
            return

        for start in range(0, len(games), 3):

            columns = st.columns(3)

            for column, (_, game) in zip(
                columns,
                games.iloc[start:start+3].iterrows()
            ):

                away = str(game["away_team"])
                home = str(game["home_team"])

                away_id = int(team_ids[away])
                home_id = int(team_ids[home])

                base = "https://cdn.nba.com/logos/nba/"

                tipoff = game["tipoff"].tz_convert(
                    "America/New_York"
                )

                with column:

                    render_game_card(
                        away,
                        home,
                        tipoff.strftime(
                            "%a, %b %d | %I:%M %p ET"
                        ),
                        f"{base}{away_id}/primary/L/logo.svg",
                        f"{base}{home_id}/primary/L/logo.svg"
                    )

    except Exception as exc:
        st.warning(f"NBA schedule unavailable: {exc}")


@st.fragment(run_every="1h")
def render_sports_dashboard():

    st.title("Upcoming Games")

    render_nfl_games()

    st.divider()

    render_nba_games()

