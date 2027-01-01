import hashlib
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import requests

from nba.config import NBA_SEASON, NBA_DATA_DIR


SOURCE_URL = (
    "https://official.nba.com/"
    "nba-injury-report-2026-27-season/"
)

ROOT = NBA_DATA_DIR / "injuries"


class ReportLinkParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return

        attrs = dict(attrs)
        href = attrs.get("href", "")

        if href:
            self.links.append(href)


def main():
    retrieved_at = datetime.now(timezone.utc)

    run_id = retrieved_at.strftime(
        "%Y%m%dT%H%M%S%fZ"
    )

    raw_dir = ROOT / "raw"
    report_dir = ROOT / "reports"

    raw_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    report = {
        "season": NBA_SEASON,
        "source_url": SOURCE_URL,
        "retrieved_at": retrieved_at.isoformat(),
        "status": "FAIL",
        "pdf_links": [],
    }

    try:
        response = requests.get(
            SOURCE_URL,
            timeout=30,
        )

        report["http_status"] = response.status_code
        report["final_url"] = response.url

        response.raise_for_status()

        raw_path = raw_dir / f"index_{run_id}.html"

        raw_path.write_bytes(response.content)

        report["raw_path"] = str(raw_path)

        report["sha256"] = hashlib.sha256(
            response.content
        ).hexdigest()

        parser = ReportLinkParser()
        parser.feed(response.text)

        links = set()

        for href in parser.links:
            url = urljoin(response.url, href)

            parsed = urlparse(url)
            host = parsed.hostname or ""

            if not (
                host == "nba.com"
                or host.endswith(".nba.com")
            ):
                continue

            if not parsed.path.lower().endswith(".pdf"):
                continue

            if not re.search(
                r"injury.?report",
                url,
                re.IGNORECASE,
            ):
                continue

            links.add(url)

        report["pdf_links"] = sorted(links)
        report["pdf_count"] = len(links)

        report["status"] = (
            "PASS" if links else "EMPTY"
        )

    except Exception as exc:
        report["error_type"] = type(exc).__name__
        report["error"] = str(exc)

    report_path = (
        report_dir / f"source_probe_{run_id}.json"
    )

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    print("NBA INJURY REPORT SOURCE PROBE")
    print("Season:", NBA_SEASON)
    print("Status:", report["status"])
    print("HTTP status:", report.get("http_status"))
    print("PDF links:", len(report["pdf_links"]))

    if report.get("error"):
        print("Error:", report["error"])

    print("\nSample report links:")

    for url in report["pdf_links"][-10:]:
        print(url)

    print("\nReport:", report_path)


if __name__ == "__main__":
    main()
