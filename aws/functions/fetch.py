"""Step 1. Download the two Qatar files and keep them in S3, unless nothing has changed since last time."""

import gzip
import hashlib
from datetime import datetime
from zoneinfo import ZoneInfo

from week.sources import SOURCES, download

from .common import bucket, get_json, put_json, s3

WEEKLY = ("property_deals", "licences")


def handler(event: dict, _context=None) -> dict:
    run = event.get("run") or f"{datetime.now(ZoneInfo('Asia/Qatar')):%Y-%m-%d}"
    before = get_json("landing/latest.json", {})
    files, now = {}, {}
    for name in WEEKLY:
        body = download(SOURCES[name].url)
        now[name] = hashlib.sha256(body).hexdigest()
        key = f"landing/{run}/{name}.csv.gz"
        s3().put_object(Bucket=bucket(), Key=key, Body=gzip.compress(body, mtime=0), Metadata={"sha256": now[name]})
        files[name] = key
    changed = [name for name in WEEKLY if now[name] != before.get("sha256", {}).get(name)]
    put_json(f"landing/{run}/manifest.json", {"run": run, "sha256": now, "files": files})
    return {"run": run, "files": files, "changed": changed, "is_new": bool(changed), "previous": before.get("files", {})}
