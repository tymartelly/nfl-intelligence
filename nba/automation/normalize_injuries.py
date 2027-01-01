from pathlib import Path
from datetime import datetime, timezone
import json

import pandas as pd

from nba.data import official_injury_normalization as injury
from nba.automation.injury_sync import fingerprint, atomic_json

ROOT = Path("data/nba/automation")

def main():

    source = json.loads(
        (ROOT / "latest_injury_download.json")
        .read_text(encoding="utf-8-sig")
    )

    assert source["season"] == "2026-27"

    pdf = Path(source["pdf"])

    assert fingerprint(pdf.read_bytes()) == source["sha256"]

    working = json.loads(
        Path("data/nba/reports/nba13_working_database.json")
        .read_text(encoding="utf-8-sig")
    )

    database = Path(working["database"])

    before = injury.fingerprint(database)

    assert before == working["database_sha256"].upper()

    stamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    output = ROOT / "normalized_injuries" / stamp

    output.mkdir(parents=True, exist_ok=False)

    atomic_json(
        output / "report.json",
        {"injury_report": source},
    )

    # Reuse the existing official NBA parser.
    # Keep automated outputs separate from research archives.
    injury.CONTEXT = output

    injury.run()

    normalized = pd.read_csv(
        output / "official_injury_normalized.csv",
        dtype={"game_id": str},
    )

    eligible = pd.read_csv(
        output / "official_pregame_availability.csv",
        dtype={"game_id": str},
    )

    assert not normalized.empty

    assert normalized["season"].eq("2026-27").all()

    assert normalized["source"].eq(
        "OFFICIAL_NBA_PDF"
    ).all()

    assert not eligible.duplicated(
        ["game_id", "player_id"]
    ).any()

    assert eligible["identity_status"].eq(
        "MATCHED"
    ).all()

    assert injury.fingerprint(database) == before

    report = {
        "status": "OFFICIAL_INJURY_NORMALIZATION_PASS",
        "season": "2026-27",
        "directory": str(output.resolve()),
        "source_sha256": source["sha256"],
        "database_sha256": before,
        "publication_et": source["publication_et"],
        "retrieved_at": source["retrieved_at"],
        "normalized_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "normalized_records": len(normalized),
        "eligible_records": len(eligible),
        "status_distribution": {
            str(key): int(value)
            for key, value in
            eligible["status"].value_counts().items()
        },
        "confirmed_out": int(
            eligible["status"].eq("OUT").sum()
        ),
        "availability_file": str(
            (output / "official_pregame_availability.csv")
            .resolve()
        ),
        "availability_sha256": injury.fingerprint(
            output / "official_pregame_availability.csv"
        ),
        "historical_training_eligible": False,
        "predictions_refreshed": False,
        "database_unchanged": True,
    }

    atomic_json(
        ROOT / "latest_normalized_injuries.json",
        report,
    )

    print(json.dumps(report, indent=2))
    print("PASS: Official injury normalization complete.")
    print("PASS: Existing database unchanged.")

if __name__ == "__main__":
    main()

