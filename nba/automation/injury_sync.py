import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
from zoneinfo import ZoneInfo
from html.parser import HTMLParser

import requests

SEASON = "2026-27"

SOURCE = "https://www.nba.com/players/injury-report"

ROOT = Path("data/nba/automation")
ARCHIVE = ROOT / "injury_reports"

ET = ZoneInfo("America/New_York")

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "*/*",
}


class LinkParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)


def fingerprint(content):
    return hashlib.sha256(content).hexdigest().upper()


def atomic_json(path, content):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(content, indent=2),
        encoding="utf-8",
    )
    temporary.replace(path)


def report_timestamp(url):

    filename = unquote(
        urlparse(url).path.split("/")[-1]
    )

    match = re.search(
        r"Injury.Report_(\d{4}-\d{2}-\d{2})_"
        r"(\d{1,2})[_:-](\d{2})(AM|PM)\.pdf$",
        filename,
        re.IGNORECASE,
    )

    if not match:
        return None

    date, hour, minute, period = match.groups()

    value = datetime.strptime(
        f"{date} {hour}:{minute} {period.upper()}",
        "%Y-%m-%d %I:%M %p",
    )

    return value.replace(
        tzinfo=ET
    ).astimezone(timezone.utc)


def official_url(url):
    parsed = urlparse(url)
    host = parsed.hostname or ""

    return (
        parsed.scheme == "https"
        and (
            host == "nba.com"
            or host.endswith(".nba.com")
        )
    )


def main():

    ROOT.mkdir(parents=True, exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)

    response = requests.get(
        SOURCE,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    if not official_url(response.url):
        raise RuntimeError("Unexpected source redirect.")

    parser = LinkParser()
    parser.feed(response.text)

    reports = {}

    for href in parser.links:

        url = urljoin(response.url, href)

        if not official_url(url):
            continue

        timestamp = report_timestamp(url)

        if timestamp is None:
            continue

        if timestamp > now:
            continue

        local_date = timestamp.astimezone(ET).date()

        if not (
            datetime(2026, 10, 1).date()
            <= local_date
            <= datetime(2027, 7, 1).date()
        ):
            continue

        reports[url] = timestamp

    if not reports:
        raise RuntimeError(
            "No eligible official PDF links found. "
            "Source discovery requires inspection."
        )

    url, timestamp = max(
        reports.items(),
        key=lambda item: item[1],
    )

    age = (
        now - timestamp
    ).total_seconds() / 60

    print("Official source:", SOURCE)
    print("PDF links discovered:", len(reports))
    print("Latest report:", url)
    print("Publication ET:", timestamp.astimezone(ET))
    print("Report age in minutes:", round(age, 2))

    pointer = ROOT / "latest_injury_download.json"

    if pointer.exists():

        previous = json.loads(
            pointer.read_text(encoding="utf-8")
        )

        previous_time = datetime.fromisoformat(
            previous["filename_timestamp_utc"]
        )

        if timestamp < previous_time:
            raise RuntimeError(
                "Source returned an older report."
            )

        if timestamp == previous_time:

            pdf = Path(previous["pdf"])

            if (
                pdf.exists()
                and fingerprint(pdf.read_bytes())
                == previous["sha256"]
            ):

                print("PASS: Report already downloaded.")
                return

    pdf_response = requests.get(
        url,
        headers=HEADERS,
        timeout=30,
    )

    pdf_response.raise_for_status()

    if not official_url(pdf_response.url):
        raise RuntimeError("Unexpected PDF redirect.")

    content = pdf_response.content

    if not content.startswith(b"%PDF-"):
        raise RuntimeError("Response is not a PDF.")

    digest = fingerprint(content)

    filename = (
        timestamp.strftime("%Y%m%dT%H%M%SZ")
        + "_" + digest[:12] + ".pdf"
    )

    pdf = ARCHIVE / filename

    if not pdf.exists():

        temporary = pdf.with_suffix(".tmp")
        temporary.write_bytes(content)
        temporary.replace(pdf)

    retrieved = datetime.now(timezone.utc)

    report = {
        "status": "OFFICIAL_PDF_DOWNLOADED",
        "season": SEASON,
        "source_url": SOURCE,
        "pdf_url": url,
        "pdf": str(pdf.resolve()),
        "sha256": digest,
        "bytes": len(content),
        "filename_timestamp_utc": timestamp.isoformat(),
        "retrieved_at": retrieved.isoformat(),
        "publication_et": timestamp.astimezone(ET).isoformat(),
        "report_age_minutes": round(age, 2),
        "historical_training_eligible": False,
        "normalization_complete": False,
        "predictions_refreshed": False,
    }

    atomic_json(pointer, report)

    print(json.dumps(report, indent=2))
    print("PASS: Official injury PDF archived.")
    print("PASS: Existing models and databases untouched.")


if __name__ == "__main__":
    main()

