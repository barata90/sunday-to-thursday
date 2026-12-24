"""Where each file comes from, who publishes it, and under which licence.

Files from the Qatar Open Data Portal travel with the repository (CC BY 4.0). The two larger ones are downloaded from their
publishers when they are needed.
"""

import csv
import gzip
import hashlib
import io
import json
import os
import time
import urllib.request
import zipfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .paths import RAW, SNAPSHOT

PORTAL = os.environ.get("WEEK_PORTAL", "https://www.data.gov.qa/api/explore/v2.1/catalog/datasets")
PATIENCE = float(os.environ.get("WEEK_PATIENCE", 3))  # seconds between two tries
CSV = "exports/csv?delimiter=%2C&timezone=Asia%2FQatar"


@dataclass(frozen=True)
class Source:
    name: str
    title: str
    publisher: str
    licence: str
    page: str
    url: str
    path: Path
    snapshot: bool

    def latest(self) -> bytes:
        """What the publisher holds right now."""
        body = download(self.url)
        return settled(body) if self.path.name.endswith(".csv.gz") else body

    def fetch(self) -> Path:
        """Download once. A file that is already there is left alone, so a build can be repeated."""
        if self.path.exists():
            return self.path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        body = self.latest()
        if self.snapshot:  # mtime=0 keeps the file identical when the content is
            body = gzip.compress(body, mtime=0)
        self.path.write_bytes(body)
        return self.path


def settled(body: bytes) -> bytes:
    """The portal sends the rows in another order each time. Sorted, the same rows always make the same file."""
    head, *rows = csv.reader(io.StringIO(body.decode("utf-8-sig"), newline=""))
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([head, *sorted(rows)])
    return out.getvalue().encode()


def download(url: str, tries: int = 4) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "sunday-to-thursday/1.0 (open data work sample)"})
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return response.read()
        except OSError:
            if attempt == tries:
                raise
            time.sleep(PATIENCE * attempt)
    raise AssertionError("unreachable")


def portal(name: str, dataset: str, title: str, publisher: str, query: str = "") -> Source:
    return Source(
        name=name,
        title=title,
        publisher=publisher,
        licence="CC BY 4.0",
        page=f"https://www.data.gov.qa/explore/dataset/{dataset}/",
        url=f"{PORTAL}/{dataset}/{CSV}{query}",
        path=SNAPSHOT / f"{name}.csv.gz",
        snapshot=True,
    )


SOURCES = {
    s.name: s
    for s in (
        portal("property_deals", "weekly-real-estates-sales-bulletin", "Weekly Real Estates Sales Bulletin", "Ministry of Justice, Qatar"),
        portal(
            "apartment_deals",
            "weekly-residential-units-sales-bulletin",
            "Weekly Residential Units Sales Bulletin",
            "Ministry of Justice, Qatar",
        ),
        portal(
            "licences",
            "license0",
            "License",
            "Ministry of Interior, Qatar",
            "&select=first_issuedate%2Csum(total)%20as%20licences&group_by=first_issuedate",
        ),
        Source(
            name="municipalities",
            title="Qatar ADM1 boundaries, simplified",
            publisher="geoBoundaries, from the Qatar Open Data Portal",
            licence="CC BY 4.0",
            page="https://www.geoboundaries.org",
            url="https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc"
            "/gbOpen/QAT/ADM1/geoBoundaries-QAT-ADM1_simplified.geojson",
            path=SNAPSHOT / "municipalities.geojson.gz",
            snapshot=True,
        ),
        Source(
            name="order_lines",
            title="Online Retail II",
            publisher="Daqing Chen, UCI Machine Learning Repository",
            licence="CC BY 4.0",
            page="https://doi.org/10.24432/C5CG6D",
            url="https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip",
            path=RAW / "online_retail_ii.zip",
            snapshot=False,
        ),
        Source(
            name="email_test",
            title="E-Mail Analytics and Data Mining Challenge",
            publisher="Kevin Hillstrom, MineThatData",
            licence="published for public analysis; no licence stated, so only totals are kept here",
            page="https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html",
            url="http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv",
            path=RAW / "email_test.csv",
            snapshot=False,
        ),
    )
}


def order_lines_workbook() -> Path:
    """The retail data is a zip with one Excel workbook and two sheets."""
    book = RAW / "online_retail_II.xlsx"
    if not book.exists():
        with zipfile.ZipFile(SOURCES["order_lines"].fetch()) as archive:
            archive.extract("online_retail_II.xlsx", RAW)
    return book


def fetch_all(refresh: bool = False) -> None:
    """Download everything. `refresh` replaces the Qatar snapshots with what the portal holds today."""
    for source in SOURCES.values():
        if refresh and source.snapshot:
            source.path.unlink(missing_ok=True)
        source.fetch()
    manifest = SNAPSHOT / "manifest.json"
    known = json.loads(manifest.read_text()) if manifest.exists() else {}
    for source in SOURCES.values():
        if source.snapshot:
            digest = hashlib.sha256(gzip.decompress(source.path.read_bytes())).hexdigest()
            if known.get(source.name, {}).get("sha256") != digest:
                known[source.name] = {
                    "title": source.title,
                    "publisher": source.publisher,
                    "page": source.page,
                    "licence": source.licence,
                    "read_on": date.today().isoformat(),
                    "sha256": digest,
                }
    manifest.write_text(json.dumps(known, indent=2) + "\n")
