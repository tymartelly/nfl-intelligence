
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"

QUARANTINE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def clean_player_statistics(dataframe, season):

    keys = [
        "game_id",
        "team",
        "player_id"
    ]

    original_count = len(dataframe)

    invalid_mask = dataframe[keys].isna().any(axis=1)

    invalid = dataframe[invalid_mask].copy()

    valid = dataframe[~invalid_mask].copy()

    if not invalid.empty:

        invalid["quarantine_reason"] = (
            "Missing required record identifier"
        )

        quarantine_path = (
            QUARANTINE_DIR /
            f"player_stats_{season}_quarantine.parquet"
        )

        invalid.to_parquet(
            quarantine_path,
            index=False
        )

        logging.warning(
            f"Quarantined {len(invalid)} player records"
        )

        logging.warning(
            f"Quarantine file: {quarantine_path}"
        )

    if valid.empty:

        raise ValueError(
            "No valid player statistics remaining."
        )

    if valid.duplicated(subset=keys).any():

        raise ValueError(
            "Duplicate player records detected."
        )

    logging.info(
        f"Original records: {original_count:,}"
    )

    logging.info(
        f"Valid records: {len(valid):,}"
    )

    logging.info(
        f"Quarantined records: {len(invalid):,}"
    )

    logging.info(
        f"Identifier completeness: "
        f"{len(valid) / original_count * 100:.3f}%"
    )

    return valid
