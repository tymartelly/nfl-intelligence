"""Missing-data preprocessing for historical player research."""

import numpy as np
import pandas as pd

from pandas.api.types import (
    is_numeric_dtype,
    is_bool_dtype,
)

from player_dataset_config import (
    DATASET_KEYS,
)

VERSION = "1.0.0"

KEYS = list(DATASET_KEYS)

DEFAULT_MIN_COVERAGE = 0.70
HIGH_COVERAGE_THRESHOLD = 0.95


def validate_feature_block(frame):

    if not set(KEYS).issubset(frame.columns):

        raise ValueError(
            "Missing feature identity columns"
        )

    if frame.columns.duplicated().any():

        raise ValueError(
            "Duplicate feature columns"
        )

    if frame[KEYS].isna().any().any():

        raise ValueError(
            "Missing identity values"
        )

    if frame.duplicated(KEYS).any():

        raise ValueError(
            "Duplicate player-game records"
        )

    if frame.empty:

        raise ValueError(
            "Empty feature block"
        )


def normalize_numeric_feature(series):

    numeric = pd.to_numeric(
        series,
        errors="raise",
    ).astype("Float64")

    return numeric.replace(
        [np.inf, -np.inf],
        pd.NA,
    )


def classify_feature_coverage(
    coverage,
    minimum_coverage=DEFAULT_MIN_COVERAGE,
):

    if coverage == 0:

        return "entirely_missing"

    if coverage < minimum_coverage:

        return "low_coverage"

    if coverage < HIGH_COVERAGE_THRESHOLD:

        return "moderate_coverage"

    return "high_coverage"


def profile_feature(
    series,
    minimum_coverage=DEFAULT_MIN_COVERAGE,
):

    numeric = (
        is_numeric_dtype(series.dtype)
        and not is_bool_dtype(series.dtype)
    )

    if numeric:

        cleaned = normalize_numeric_feature(
            series
        )

        infinite = int(
            (
                series.notna()
                & cleaned.isna()
            ).sum()
        )

    else:

        cleaned = series
        infinite = 0

    records = len(cleaned)

    observed = int(
        cleaned.notna().sum()
    )

    missing = records - observed

    coverage = (
        observed / records
        if records
        else 0.0
    )

    unique_values = int(
        cleaned.nunique(dropna=True)
    )

    constant = (
        observed > 0
        and unique_values == 1
    )

    coverage_status = classify_feature_coverage(
        coverage,
        minimum_coverage,
    )

    if observed == 0:

        proposed_action = "exclude_all_missing"

    elif constant:

        proposed_action = "exclude_constant"

    elif coverage < minimum_coverage:

        proposed_action = "review_low_coverage"

    elif not numeric:

        proposed_action = "review_categorical_encoding"

    elif missing:

        proposed_action = "preserve_with_missing_indicator"

    else:

        proposed_action = "preserve_numeric"

    return {
        "feature_id": str(series.name),
        "data_type": str(series.dtype),
        "numeric_feature": numeric,
        "records": records,
        "observed_records": observed,
        "missing_records": missing,
        "infinite_values": infinite,
        "coverage_pct": 100 * coverage,
        "unique_values": unique_values,
        "constant_feature": constant,
        "coverage_status": coverage_status,
        "proposed_action": proposed_action,
        "research_only": True,
        "model_training_eligible": False,
        "preprocessing_version": VERSION,
    }


def build_missingness_profile(
    frame,
    minimum_coverage=DEFAULT_MIN_COVERAGE,
):

    validate_feature_block(frame)

    if not 0 <= minimum_coverage <= 1:

        raise ValueError(
            "Coverage threshold must be between 0 and 1"
        )

    features = [
        column
        for column in frame.columns
        if column not in KEYS
    ]

    return pd.DataFrame([
        profile_feature(
            frame[column],
            minimum_coverage,
        )
        for column in features
    ])


def build_missingness_indicators(
    frame,
    feature_ids,
):

    validate_feature_block(frame)

    if isinstance(feature_ids, str):

        raise TypeError(
            "Feature IDs must be a collection"
        )

    feature_ids = list(feature_ids)

    if len(feature_ids) != len(set(feature_ids)):

        raise ValueError(
            "Duplicate feature requests"
        )

    unknown = set(feature_ids) - (
        set(frame.columns) - set(KEYS)
    )

    if unknown:

        raise ValueError(
            f"Unknown features: {sorted(unknown)}"
        )

    indicators = {}

    for feature in feature_ids:

        series = frame[feature]

        if (
            is_numeric_dtype(series.dtype)
            and not is_bool_dtype(series.dtype)
        ):

            series = normalize_numeric_feature(
                series
            )

        indicators[
            f"{feature}__missing"
        ] = series.isna().astype("uint8")

    return pd.concat(
        [
            frame[KEYS].copy(),
            pd.DataFrame(
                indicators,
                index=frame.index,
            ),
        ],
        axis=1,
    )


def build_target_missingness_report(
    outcomes,
    target_names,
):

    validate_feature_block(outcomes)

    records = []

    for target in target_names:

        if target not in outcomes.columns:

            raise ValueError(
                f"Missing target: {target}"
            )

        series = normalize_numeric_feature(
            outcomes[target]
        )

        records.append({
            "target": target,
            "records": len(series),
            "observed": int(
                series.notna().sum()
            ),
            "missing": int(
                series.isna().sum()
            ),
            "valid_zeros": int(
                series.eq(0).sum()
            ),
            "target_imputation_allowed": False,
            "training_authorized": False,
        })

    return pd.DataFrame(records)


def build_preprocessing_plan(
    dataset,
    minimum_coverage=DEFAULT_MIN_COVERAGE,
):

    if dataset["partition"] != "development":

        raise PermissionError(
            "Preprocessing plans must be derived "
            "from development data only."
        )

    profiles = []

    for name, block in (
        dataset["feature_blocks"].items()
    ):

        profile = build_missingness_profile(
            block,
            minimum_coverage,
        )

        profile["feature_block"] = name

        profiles.append(profile)

    feature_profile = pd.concat(
        profiles,
        ignore_index=True,
    )

    if feature_profile["feature_id"].duplicated().any():

        raise ValueError(
            "Duplicate features across blocks"
        )

    target_profile = build_target_missingness_report(
        dataset["outcomes"],
        dataset["target_names"],
    )

    return {
        "position": dataset["position"],
        "season": dataset["season"],
        "partition": dataset["partition"],
        "feature_profile": feature_profile,
        "target_profile": target_profile,
        "minimum_coverage": minimum_coverage,
        "missing_values_preserved": True,
        "target_imputation_allowed": False,
        "preprocessing_fitted": False,
        "research_only": True,
        "training_authorized": False,
        "prediction_authorized": False,
        "preprocessing_version": VERSION,
    }


def summarize_preprocessing_plan(plan):

    return (
        plan["feature_profile"]
        .groupby(
            ["feature_block", "proposed_action"]
        )
        .size()
        .reset_index(name="features")
    )


def fit_preprocessor(*args, **kwargs):

    raise PermissionError(
        "Preprocessing parameter fitting "
        "is not currently authorized."
    )
