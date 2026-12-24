"""Step 2. Hold the new property file against its contract. `stop` ends the run, `tell` ends up in Saturday's message."""

from pathlib import Path

from week import quality
from week.paths import SNAPSHOT

from .common import CODE, bucket, put_json, s3


def local(key: str, name: str) -> Path:
    path = Path("/tmp") / name
    s3().download_file(bucket(), key, str(path))
    return path


def handler(event: dict, _context=None) -> dict:
    new = quality.read(local(event["files"]["property_deals"], "new.csv.gz"))
    earlier = event["previous"].get("property_deals")
    shipped = SNAPSHOT if SNAPSHOT.exists() else CODE / "data" / "snapshot"
    old = quality.read(local(earlier, "old.csv.gz") if earlier else shipped / "property_deals.csv.gz")
    findings = quality.inspect(new, old)
    result = {"may_build": quality.may_build(findings), "findings": [f.as_dict() for f in findings], "rows": len(new), "rows_before": len(old)}
    put_json(f"landing/{event['run']}/gate.json", result)
    return event | result
