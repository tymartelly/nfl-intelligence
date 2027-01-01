from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import urllib.request
import urllib.error


ROOT = Path(__file__).resolve().parent
STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
OUT = ROOT / "research_evidence" / "phase24e" / STAMP
OUT.mkdir(parents=True, exist_ok=False)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def get_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "nfl-intelligence-research",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


def download(url, destination):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "nfl-intelligence-research",
        },
    )
    temporary = destination.with_suffix(
        destination.suffix + ".part"
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        with temporary.open("wb") as handle:
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                handle.write(block)
    temporary.replace(destination)
    return sha256(destination)


release_tags = (
    "stats_player",
    "schedules",
)

inventory = []
release_metadata = {}

for tag in release_tags:
    api_url = (
        "https://api.github.com/repos/"
        "nflverse/nflverse-data/releases/tags/"
        + tag
    )
    release = get_json(api_url)
    release_metadata[tag] = release

    release_dir = OUT / tag
    release_dir.mkdir(parents=False, exist_ok=False)
    metadata_path = release_dir / "release_metadata.json"
    metadata_path.write_text(
        json.dumps(release, indent=2),
        encoding="utf-8",
    )

    selected_assets = []
    for asset in release["assets"]:
        name = asset["name"]
        if tag == "stats_player":
            selected = (
                name.endswith(".parquet")
                and any(
                    name == f"stats_player_post_{season}.parquet"
                    for season in range(2016, 2027)
                )
            )
        else:
            selected = name in (
                "games.parquet",
                "games.csv",
                "timestamp.json",
                "timestamp.txt",
            )

        if not selected:
            continue

        destination = release_dir / name
        try:
            actual_hash = download(
                asset["browser_download_url"],
                destination,
            )
            status = "acquired"
        except (urllib.error.URLError, TimeoutError) as error:
            actual_hash = None
            status = f"failed:{type(error).__name__}"

        inventory.append({
            "source_name": "nflverse/nflverse-data",
            "release_tag": tag,
            "release_name": release["name"],
            "release_published_at": release["published_at"],
            "release_updated_at": release["updated_at"],
            "release_created_at": release["created_at"],
            "asset_name": name,
            "asset_url": asset["browser_download_url"],
            "asset_api_url": asset["url"],
            "asset_created_at": asset["created_at"],
            "asset_updated_at": asset["updated_at"],
            "asset_declared_digest": asset["digest"],
            "asset_size": asset["size"],
            "local_path":
                str(destination.resolve()),
            "local_sha256": actual_hash,
            "retrieval_timestamp_utc": utc_now(),
            "acquisition_status": status,
            "historical_publication_verified": False,
            "historical_source_version_verified": False,
            "source_completion_verified": False,
            "schedule_publication_verified": False,
        })
        selected_assets.append(name)

    inventory.append({
        "source_name": "nflverse/nflverse-data",
        "release_tag": tag,
        "release_name": release["name"],
        "release_published_at": release["published_at"],
        "release_updated_at": release["updated_at"],
        "release_created_at": release["created_at"],
        "asset_name": "release_metadata.json",
        "asset_url": api_url,
        "asset_api_url": api_url,
        "asset_created_at": None,
        "asset_updated_at": None,
        "asset_declared_digest": None,
        "local_path":
            str(metadata_path.resolve()),
        "local_sha256": sha256(metadata_path),
        "retrieval_timestamp_utc": utc_now(),
        "acquisition_status": "acquired",
        "selected_assets": selected_assets,
        "historical_publication_verified": False,
        "historical_source_version_verified": False,
        "source_completion_verified": False,
        "schedule_publication_verified": False,
    })

inventory_path = OUT / "phase24e_external_evidence_inventory.csv"
pd_inventory = __import__("pandas").DataFrame(inventory)
pd_inventory.to_csv(inventory_path, index=False)

report = {
    "created_at_utc": utc_now(),
    "phase": "24E",
    "output_directory": str(OUT),
    "sources": inventory,
    "acquired_assets": int(
        sum(
            row["acquisition_status"] == "acquired"
            for row in inventory
        )
    ),
    "historical_publication_verified": False,
    "historical_source_version_verified": False,
    "source_completion_verified": False,
    "schedule_publication_verified": False,
    "unresolved_reason":
        "Release asset publication and updated-at timestamps "
        "are not proof that every historical value existed "
        "before each 60-minute reference cutoff.",
}

report_path = OUT / "phase24e_acquisition_report.json"
report_path.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)

print(json.dumps({
    "output_directory": str(OUT),
    "acquired_assets": report["acquired_assets"],
    "report": str(report_path),
}, indent=2))
