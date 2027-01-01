"""Offline historical NBA parsing probe."""

import json
import hashlib
import importlib

from nba.config import NBA_DATA_DIR, NBA_SEASON
from nba.data.probe_game_data import ENDPOINTS
from nba_api.stats.library.http import NBAStatsResponse


def parse_endpoint(raw, module_name, class_name):

    module = importlib.import_module(
        f"nba_api.stats.endpoints.{module_name}"
    )

    endpoint_class = getattr(module, class_name)

    endpoint = endpoint_class(
        game_id="0022600001",
        get_request=False,
    )

    endpoint.nba_response = NBAStatsResponse(
        response=raw.decode("utf-8"),
        status_code=200,
        url="offline://verified-local-snapshot",
    )

    endpoint.load_response()

    return endpoint.get_data_frames()


def main():

    root = (
        NBA_DATA_DIR / "raw"
        / NBA_SEASON / "historical_games"
    )

    results = []

    for name, module_name, class_name in ENDPOINTS:

        result = {
            "dataset": name,
            "status": "UNAVAILABLE",
        }

        for folder in sorted(root.iterdir()):

            raw_path = folder / f"{name}.json"
            metadata_path = folder / f"{name}.metadata.json"

            if not raw_path.exists():
                continue

            if not metadata_path.exists():
                continue

            metadata = json.loads(
                metadata_path.read_text(encoding="utf-8")
            )

            if metadata.get("status") != "PASS":
                continue

            try:

                assert metadata["season"] == NBA_SEASON

                raw = raw_path.read_bytes()

                assert (
                    hashlib.sha256(raw).hexdigest()
                    == metadata["sha256"]
                )

                frames = parse_endpoint(
                    raw, module_name, class_name
                )

                actual = [
                    {
                        "rows": len(frame),
                        "columns": list(frame.columns),
                    }
                    for frame in frames
                ]

                expected = [
                    {
                        "rows": table["rows"],
                        "columns": table["columns"],
                    }
                    for table in metadata["tables"]
                ]

                assert actual == expected, (
                    "Parsed schema differs from metadata."
                )

                for frame in frames:

                    if "gameId" in frame.columns:

                        ids = set(
                            frame["gameId"]
                            .dropna()
                            .astype(str)
                        )

                        if ids and ids != {folder.name}:
                            raise ValueError(
                                f"Game ID mismatch: {ids}"
                            )

                result.update({
                    "status": "PASS",
                    "game_id": folder.name,
                    "tables": actual,
                })

            except Exception as exc:

                result.update({
                    "status": "FAIL",
                    "game_id": folder.name,
                    "error": repr(exc),
                })

            break

        results.append(result)

        print(name, result["status"])

        if result["status"] == "PASS":

            for table in result["tables"]:
                print("  Rows:", table["rows"])

        else:
            print(" ", result.get("error", ""))

    report = {
        "season": NBA_SEASON,
        "results": results,
        "passed": sum(
            item["status"] == "PASS"
            for item in results
        ),
        "total": len(results),
    }

    path = (
        NBA_DATA_DIR / "reports"
        / "offline_ingestion_probe.json"
    )

    path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\nPassed:", report["passed"], "/", report["total"])
    print("Report:", path)

    if report["passed"] != report["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
