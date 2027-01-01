"""Central feature quality and missingness analysis."""

import hashlib

import numpy as np
import pandas as pd

from central_matchup_spine import KEYS

from central_dataset_safety import (
    validate_research_dataset,
)

VERSION = "1.0.0"

POSITIONS = (
    "QB",
    "RB",
    "WR",
    "TE",
)

MIN_CORRELATION_SAMPLE = 50

CORRELATION_THRESHOLD = 0.95

MAX_CORRELATION_FEATURES = 500


def classify_coverage(coverage):

    if coverage == 0:

        return "unavailable"

    if coverage < 10:

        return "extremely_sparse"

    if coverage < 50:

        return "sparse"

    if coverage < 80:

        return "moderate"

    if coverage < 95:

        return "high"

    return "excellent"


def profile_feature(series):

    total = len(series)

    missing = int(series.isna().sum())

    observed = series.dropna()

    count = len(observed)

    coverage = (
        count / total * 100
        if total else 0.0
    )

    unique = int(
        observed.nunique()
    )

    numeric = (
        pd.api.types.is_numeric_dtype(series)
        or pd.api.types.is_bool_dtype(series)
    )

    dominant_share = np.nan

    if count:

        dominant_share = float(
            observed.value_counts(
                normalize=True
            ).iloc[0]
        )

    result = {
        "total_records": total,
        "observed_records": count,
        "missing_records": missing,
        "coverage_pct": coverage,
        "missing_pct":
            100 - coverage if total else np.nan,
        "distinct_values": unique,
        "coverage_class":
            classify_coverage(coverage),
        "numeric_feature": numeric,
        "constant_feature":
            count > 0 and unique == 1,
        "near_constant_feature":
            unique > 1
            and dominant_share >= 0.99,
        "dominant_value_share":
            dominant_share,
        "nonfinite_records": 0,
        "finite_records": 0,
        "mean": np.nan,
        "standard_deviation": np.nan,
        "minimum": np.nan,
        "maximum": np.nan,
        "median": np.nan,
        "p25": np.nan,
        "p75": np.nan,
    }

    if numeric and count:

        values = pd.to_numeric(
            observed,
            errors="coerce",
        ).astype(float)

        finite = values[
            np.isfinite(values)
        ]

        result["nonfinite_records"] = (
            count - len(finite)
        )

        result["finite_records"] = len(finite)

        if len(finite):

            result.update({
                "mean": finite.mean(),
                "standard_deviation":
                    finite.std(ddof=1),
                "minimum": finite.min(),
                "maximum": finite.max(),
                "median": finite.median(),
                "p25": finite.quantile(0.25),
                "p75": finite.quantile(0.75),
            })

    if count == 0:

        status = "unavailable"

    elif result["nonfinite_records"] > 0:

        status = "nonfinite_review"

    elif result["constant_feature"]:

        status = "constant"

    elif result["near_constant_feature"]:

        status = "near_constant"

    elif not numeric:

        status = "encoding_review"

    elif coverage < 10:

        status = "extremely_sparse"

    elif coverage < 50:

        status = "sparse"

    else:

        status = "research_candidate"

    result["quality_status"] = status

    return result


def feature_digest(series):

    hashed = pd.util.hash_pandas_object(
        series,
        index=False,
    )

    digest = hashlib.sha256()

    digest.update(
        str(series.dtype).encode("utf-8")
    )

    digest.update(
        hashed.to_numpy().tobytes()
    )

    return digest.hexdigest()


def find_exact_duplicates(matrix, names):

    groups = {}

    records = []

    for name in sorted(names):

        series = matrix[name]

        if series.notna().sum() == 0:

            continue

        if series.nunique(dropna=True) <= 1:

            continue

        fingerprint = feature_digest(
            series
        )

        representatives = groups.setdefault(
            fingerprint,
            [],
        )

        duplicate_of = None

        for representative in representatives:

            if series.equals(
                matrix[representative]
            ):

                duplicate_of = representative

                break

        if duplicate_of is None:

            representatives.append(name)

        else:

            records.append({
                "feature_id": name,
                "duplicate_of":
                    duplicate_of,
                "relationship":
                    "exact_duplicate",
                "observed_records":
                    int(series.notna().sum()),
            })

    return pd.DataFrame(
        records,
        columns=[
            "feature_id",
            "duplicate_of",
            "relationship",
            "observed_records",
        ],
    )


def find_high_correlations(
    matrix,
    names,
    *,
    threshold=CORRELATION_THRESHOLD,
    min_sample=MIN_CORRELATION_SAMPLE,
):

    names = list(
        dict.fromkeys(names)
    )

    if len(names) > MAX_CORRELATION_FEATURES:

        raise ValueError(
            "Correlation requests are limited "
            "to 500 features per block"
        )

    records = []

    if len(names) < 2:

        return pd.DataFrame(
            columns=[
                "feature_a",
                "feature_b",
                "correlation",
                "paired_observations",
                "relationship",
            ]
        )

    numeric = matrix[names].apply(
        pd.to_numeric,
        errors="coerce",
    ).astype(float)

    numeric = numeric.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    correlations = numeric.corr(
        method="pearson",
        min_periods=min_sample,
    )

    observed = numeric.notna().astype(
        "int64"
    )

    paired_counts = observed.T @ observed

    for i, first in enumerate(names):

        for second in names[i + 1:]:

            value = correlations.loc[
                first,
                second,
            ]

            if pd.isna(value):

                continue

            if abs(value) < threshold:

                continue

            count = int(
                paired_counts.loc[
                    first,
                    second,
                ]
            )

            records.append({
                "feature_a": first,
                "feature_b": second,
                "correlation": float(value),
                "paired_observations": count,
                "relationship":
                    "high_positive_correlation"
                    if value > 0
                    else "high_negative_correlation",
            })

    return pd.DataFrame(
        records,
        columns=[
            "feature_a",
            "feature_b",
            "correlation",
            "paired_observations",
            "relationship",
        ],
    )


def build_feature_quality_report(
    dataset,
    *,
    position=None,
    calculate_duplicates=True,
    calculate_correlations=False,
):

    validate_research_dataset(
        dataset
    )

    matrix = dataset["features"]

    context = dataset["context"]

    registry = dataset["registry"].copy()

    if position is not None:

        if position not in POSITIONS:

            raise ValueError(
                f"Unsupported position: {position}"
            )

        requested = context.loc[
            context["model_position"].eq(
                position
            ),
            KEYS,
        ]

        matrix = matrix.merge(
            requested,
            on=KEYS,
            how="inner",
            validate="one_to_one",
        )

    if matrix.empty:

        raise ValueError(
            "No player-game records available"
        )

    records = []

    names = registry[
        "central_feature_id"
    ].tolist()

    for name in names:

        record = profile_feature(
            matrix[name]
        )

        record["central_feature_id"] = name

        record["model_position"] = (
            position or "ALL"
        )

        records.append(record)

    profiles = pd.DataFrame(records)

    profiles = registry.merge(
        profiles,
        on="central_feature_id",
        how="left",
        validate="one_to_one",
    )

    duplicates = pd.DataFrame()

    if calculate_duplicates:

        duplicates = find_exact_duplicates(
            matrix,
            names,
        )

    profiles["exact_duplicate"] = False

    profiles["duplicate_of"] = pd.NA

    if not duplicates.empty:

        mapping = duplicates.set_index(
            "feature_id"
        )["duplicate_of"]

        profiles["duplicate_of"] = (
            profiles["central_feature_id"]
            .map(mapping)
        )

        profiles["exact_duplicate"] = (
            profiles["duplicate_of"]
            .notna()
        )

    correlations = []

    if calculate_correlations:

        eligible = profiles.loc[
            profiles["quality_status"].eq(
                "research_candidate"
            )
            & profiles["numeric_feature"]
            & ~profiles["exact_duplicate"]
        ]

        for family, group in eligible.groupby(
            "feature_family"
        ):

            feature_names = group[
                "central_feature_id"
            ].tolist()

            if (
                len(feature_names)
                > MAX_CORRELATION_FEATURES
            ):

                raise ValueError(
                    f"Correlation family too large: "
                    f"{family}. Request a smaller "
                    "feature subset."
                )

            result = find_high_correlations(
                matrix,
                feature_names,
            )

            if not result.empty:

                result["feature_family"] = (
                    family
                )

                correlations.append(result)

    correlation_report = (
        pd.concat(
            correlations,
            ignore_index=True,
        )
        if correlations
        else pd.DataFrame()
    )

    profiles["research_only"] = True

    profiles["pregame_feature_eligible"] = False

    profiles["model_training_eligible"] = False

    profiles["quality_version"] = VERSION

    return {
        "profiles": profiles,
        "duplicates": duplicates,
        "correlations": correlation_report,
        "records": len(matrix),
        "position": position or "ALL",
        "features_removed": 0,
    }


def summarize_quality(report):

    profiles = report["profiles"]

    return (
        profiles.groupby([
            "source_engine",
            "feature_family",
        ])
        .agg(
            features=(
                "central_feature_id",
                "size",
            ),
            mean_coverage_pct=(
                "coverage_pct",
                "mean",
            ),
            unavailable=(
                "coverage_class",
                lambda x: x.eq(
                    "unavailable"
                ).sum(),
            ),
            constant=(
                "constant_feature",
                "sum",
            ),
            near_constant=(
                "near_constant_feature",
                "sum",
            ),
            exact_duplicates=(
                "exact_duplicate",
                "sum",
            ),
            nonfinite_values=(
                "nonfinite_records",
                "sum",
            ),
        )
        .round(2)
        .reset_index()
    )
