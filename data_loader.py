
import streamlit as st

from database import (
    get_teams,
    get_schedule,
    get_available_seasons,
    get_completed_games
)


@st.cache_data(ttl=300)
def load_teams():
    return get_teams()


@st.cache_data(ttl=300)
def load_schedule(season):
    return get_schedule(season)


@st.cache_data(ttl=300)
def load_seasons():
    return get_available_seasons()


@st.cache_data(ttl=300)
def load_completed_games(season):
    return get_completed_games(season)
