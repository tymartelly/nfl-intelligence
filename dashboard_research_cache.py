"""Bounded, database-aware historical research caching."""

from pathlib import Path

import streamlit as st

from individual_player_config import DB_PATH

from individual_player_directory import (
    load_player_directory,
    load_player_career_profile,
)

from individual_player_performance import (
    load_individual_game_logs,
)

from system_research_integration import (
    load_integrated_player_research,
    get_integration_policy,
)


VERSION = "1.0.0"

CACHE_TTL_SECONDS = 300

CACHE_MAX_ENTRIES = 32


def database_cache_token(database_path=DB_PATH):

    path = Path(database_path).resolve()

    metadata = path.stat()

    wal = Path(str(path) + ".wal")

    wal_metadata = wal.stat() if wal.exists() else None

    return (
        str(path),
        metadata.st_size,
        metadata.st_mtime_ns,
        metadata.st_ctime_ns,
        metadata.st_ino,
        (
            wal_metadata.st_size,
            wal_metadata.st_mtime_ns,
        ) if wal_metadata else None,
    )


@st.cache_data(
    ttl=CACHE_TTL_SECONDS,
    max_entries=CACHE_MAX_ENTRIES,
    persist=None,
    show_spinner=False,
)
def _cached_directory(
    position,
    season,
    search,
    token,
):

    return load_player_directory(
        position=position,
        season=season,
        search=search,
        database_path=token[0],
    )


@st.cache_data(
    ttl=CACHE_TTL_SECONDS,
    max_entries=CACHE_MAX_ENTRIES,
    persist=None,
    show_spinner=False,
)
def _cached_profile(
    player_id,
    token,
):

    return load_player_career_profile(
        player_id,
        database_path=token[0],
    )


@st.cache_data(
    ttl=CACHE_TTL_SECONDS,
    max_entries=CACHE_MAX_ENTRIES,
    persist=None,
    show_spinner=False,
)
def _cached_game_logs(
    player_id,
    position,
    season,
    token,
):

    return load_individual_game_logs(
        player_id,
        position,
        season=season,
        database_path=token[0],
    )


@st.cache_data(
    ttl=CACHE_TTL_SECONDS,
    max_entries=8,
    persist=None,
    show_spinner=False,
)
def _cached_integrated_research(
    player_id,
    position,
    season,
    window,
    token,
):

    return load_integrated_player_research(
        player_id,
        position,
        season=season,
        window=window,
        database_path=token[0],
    )


def cached_player_directory(
    position=None,
    season=None,
    search=None,
    database_path=DB_PATH,
):

    return _cached_directory(
        position,
        season,
        search,
        database_cache_token(database_path),
    )


def cached_player_profile(
    player_id,
    database_path=DB_PATH,
):

    return _cached_profile(
        player_id,
        database_cache_token(database_path),
    )


def cached_player_game_logs(
    player_id,
    position,
    season=None,
    database_path=DB_PATH,
):

    return _cached_game_logs(
        player_id,
        position,
        season,
        database_cache_token(database_path),
    )


def cached_integrated_research(
    player_id,
    position,
    season=None,
    window=5,
    database_path=DB_PATH,
):

    policy = get_integration_policy()

    if policy["training_authorized"]:
        raise RuntimeError(
            "Unexpected training authorization"
        )

    if policy["prediction_authorized"]:
        raise RuntimeError(
            "Unexpected prediction authorization"
        )

    result = _cached_integrated_research(
        player_id,
        position,
        season,
        window,
        database_cache_token(database_path),
    )

    if not result["research_only"]:
        raise RuntimeError(
            "Non-research package rejected"
        )

    if result["prediction_authorized"]:
        raise RuntimeError(
            "Unauthorized prediction package rejected"
        )

    return result


def clear_research_cache():

    _cached_directory.clear()
    _cached_profile.clear()
    _cached_game_logs.clear()
    _cached_integrated_research.clear()


def get_cache_policy():

    return {
        "version": VERSION,
        "ttl_seconds": CACHE_TTL_SECONDS,
        "directory_max_entries": CACHE_MAX_ENTRIES,
        "profile_max_entries": CACHE_MAX_ENTRIES,
        "game_log_max_entries": CACHE_MAX_ENTRIES,
        "integrated_research_max_entries": 8,
        "persistent_disk_cache": False,
        "database_metadata_invalidation": True,
        "wal_metadata_invalidation": True,
        "authorization_cached": False,
        "upcoming_eligibility_cached": False,
        "prediction_outputs_cached": False,
    }
