
from datetime import datetime, timedelta, timezone


HISTORICAL_ELIGIBILITY_VERSION = "1.0.0"

PREDICTION_CUTOFF_MINUTES = 60
GAME_WINDOW_HOURS = 4

GLOBAL_PUBLICATION_BUFFER_HOURS = 8

GLOBAL_MODEL_CYCLE_HOURS = (
    0,
    6,
    12,
    18,
)

SUPPORTED_DATA_TYPES = (
    "archived_operational_forecast",
    "retrospective_hindcast",
    "historical_reanalysis",
    "unknown",
)


def parse_utc_timestamp(value):

    if value is None:
        return None

    if isinstance(value, str):

        value = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    if not isinstance(value, datetime):
        raise TypeError(
            "Timestamp must be a datetime or ISO string"
        )

    if (
        value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise ValueError(
            "Timezone-aware timestamp required"
        )

    return value.astimezone(timezone.utc)


def get_prediction_cutoff(kickoff_utc):

    kickoff = parse_utc_timestamp(kickoff_utc)

    if kickoff is None:
        raise ValueError("Kickoff timestamp required")

    return kickoff - timedelta(
        minutes=PREDICTION_CUTOFF_MINUTES
    )


def get_game_weather_window(kickoff_utc):

    kickoff = parse_utc_timestamp(kickoff_utc)

    if kickoff is None:
        raise ValueError("Kickoff timestamp required")

    return (
        kickoff,
        kickoff + timedelta(
            hours=GAME_WINDOW_HOURS
        ),
    )


def estimate_publication_time(
    model_run_time_utc,
    buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS,
):

    model_run = parse_utc_timestamp(
        model_run_time_utc
    )

    if model_run is None:
        raise ValueError("Model run timestamp required")

    if buffer_hours < 0:
        raise ValueError(
            "Publication buffer cannot be negative"
        )

    return model_run + timedelta(
        hours=buffer_hours
    )


def select_candidate_model_run(
    kickoff_utc,
    *,
    buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS,
    cycle_hours=GLOBAL_MODEL_CYCLE_HOURS,
):

    cutoff = get_prediction_cutoff(
        kickoff_utc
    )

    if buffer_hours < 0:
        raise ValueError(
            "Publication buffer cannot be negative"
        )

    cycle_hours = sorted(set(cycle_hours))

    if not cycle_hours:
        raise ValueError(
            "At least one model cycle required"
        )

    if any(
        not isinstance(hour, int)
        or hour < 0
        or hour > 23
        for hour in cycle_hours
    ):
        raise ValueError(
            "Model cycle hours must be integers 0-23"
        )

    latest_initialization = (
        cutoff - timedelta(hours=buffer_hours)
    )

    candidates = []

    for days_back in (0, 1):

        day = (
            latest_initialization
            - timedelta(days=days_back)
        )

        for hour in cycle_hours:

            candidate = day.replace(
                hour=hour,
                minute=0,
                second=0,
                microsecond=0,
            )

            if candidate <= latest_initialization:
                candidates.append(candidate)

    if not candidates:
        raise ValueError(
            "No suitable model cycle found"
        )

    selected = max(candidates)

    estimated_publication = (
        estimate_publication_time(
            selected,
            buffer_hours,
        )
    )

    return {
        "model_run_time_utc": selected,
        "estimated_publication_utc":
            estimated_publication,
        "prediction_cutoff_utc": cutoff,
        "publication_buffer_hours": buffer_hours,
        "availability_classification":
            "estimated_publication",
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
    }


def assess_historical_forecast(
    *,
    kickoff_utc,
    model_run_time_utc=None,
    publication_time_utc=None,
    publication_evidence_verified=False,
    publication_evidence_reference=None,
    forecast_start_utc=None,
    forecast_end_utc=None,
    data_type="unknown",
    metadata_verified=False,
    buffer_hours=GLOBAL_PUBLICATION_BUFFER_HOURS,
):

    kickoff = parse_utc_timestamp(
        kickoff_utc
    )

    cutoff = get_prediction_cutoff(
        kickoff
    )

    window_start, window_end = (
        get_game_weather_window(kickoff)
    )

    model_run = parse_utc_timestamp(
        model_run_time_utc
    )

    publication = parse_utc_timestamp(
        publication_time_utc
    )

    forecast_start = parse_utc_timestamp(
        forecast_start_utc
    )

    forecast_end = parse_utc_timestamp(
        forecast_end_utc
    )

    blockers = []

    if data_type not in SUPPORTED_DATA_TYPES:

        blockers.append(
            "unsupported_data_type"
        )

    if data_type != "archived_operational_forecast":

        blockers.append(
            "not_archived_operational_forecast"
        )

    if model_run is None:

        blockers.append(
            "missing_model_run_timestamp"
        )

    elif model_run >= cutoff:

        blockers.append(
            "model_run_not_before_cutoff"
        )

    estimated_publication = None

    if model_run is not None:

        estimated_publication = (
            estimate_publication_time(
                model_run,
                buffer_hours,
            )
        )

    has_evidence_reference = (
        isinstance(
            publication_evidence_reference,
            str,
        )
        and bool(
            publication_evidence_reference.strip()
        )
    )

    if publication is None:

        blockers.append(
            "missing_publication_timestamp"
        )

    if publication_evidence_verified is not True:

        blockers.append(
            "publication_evidence_not_verified"
        )

    if not has_evidence_reference:

        blockers.append(
            "missing_publication_evidence_reference"
        )

    if publication is not None:

        if publication > cutoff:

            blockers.append(
                "publication_after_cutoff"
            )

        if (
            model_run is not None
            and publication < model_run
        ):

            blockers.append(
                "publication_before_model_run"
            )

    if (
        forecast_start is None
        or forecast_end is None
    ):

        blockers.append(
            "missing_forecast_window"
        )

    else:

        if forecast_end <= forecast_start:

            blockers.append(
                "invalid_forecast_window"
            )

        if forecast_start > window_start:

            blockers.append(
                "forecast_starts_after_kickoff"
            )

        if forecast_end < window_end:

            blockers.append(
                "forecast_ends_before_game_window"
            )

        if (
            model_run is not None
            and forecast_start < model_run
        ):

            blockers.append(
                "forecast_starts_before_model_run"
            )

    if metadata_verified is not True:

        blockers.append(
            "stadium_metadata_not_verified"
        )

    if data_type == "retrospective_hindcast":

        classification = "retrospective_hindcast"

    elif data_type == "historical_reanalysis":

        classification = "historical_reanalysis"

    elif data_type != "archived_operational_forecast":

        classification = "unknown_availability"

    elif (
        publication is not None
        and model_run is not None
        and publication >= model_run
        and publication_evidence_verified is True
        and has_evidence_reference
    ):

        classification = (
            "verified_historical_publication"
        )

    elif estimated_publication is not None:

        classification = "estimated_publication"

    else:

        classification = "unknown_availability"

    timestamp_checks_passed = not blockers

    # Timestamp checks alone cannot authorize
    # historical forecast use. Actual source evidence,
    # hourly coverage and feature lineage must also
    # be validated by downstream components.

    blockers.append(
        "forecast_content_and_lineage_not_verified"
    )

    return {
        "eligibility_schema_version":
            HISTORICAL_ELIGIBILITY_VERSION,
        "data_type": data_type,
        "availability_classification":
            classification,
        "kickoff_utc": kickoff,
        "prediction_cutoff_utc": cutoff,
        "window_start_utc": window_start,
        "window_end_utc": window_end,
        "model_run_time_utc": model_run,
        "publication_time_utc": publication,
        "estimated_publication_utc":
            estimated_publication,
        "publication_evidence_reference":
            publication_evidence_reference,
        "publication_evidence_verified":
            publication_evidence_verified is True,
        "forecast_start_utc": forecast_start,
        "forecast_end_utc": forecast_end,
        "metadata_verified":
            metadata_verified is True,
        "timestamp_checks_passed":
            timestamp_checks_passed,
        "pregame_forecast_eligible": False,
        "model_training_eligible": False,
        "eligibility_blockers": blockers,
    }
