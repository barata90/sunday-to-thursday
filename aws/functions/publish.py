"""Step 4. Compare the new numbers with last week's, publish them, and write to the people who read the report."""

import os

import boto3

from .common import bucket, get_json, put_json, s3


def changes(old: dict, new: dict) -> list[str]:
    """Only numbers whose published form changed. Nobody wants to read that the tenth decimal moved."""
    lines = []
    for name, claim in new.items():
        before = old.get(name, {}).get("display")
        if before != claim["display"]:
            lines.append(f"{name}: {before or 'new'} is now {claim['display']}")
    return lines


def message(event: dict, moved: list[str]) -> str:
    parts = [f"The week was worked out again on {event['run']}. {len(moved)} published numbers changed." if moved else "Nothing that we publish has changed."]
    if moved:
        parts.append("\n".join(moved[:40]))
    if event["findings"]:
        parts.append("Please look at this:\n" + "\n".join(f["message"] for f in event["findings"]))
    return "\n\n".join(parts)


def handler(event: dict, _context=None) -> dict:
    run, client = event["run"], s3()
    new = get_json(f"build/{run}/json/claims.json")
    moved = changes(get_json("published/json/claims.json", {}), new)
    for page in client.get_paginator("list_objects_v2").paginate(Bucket=bucket(), Prefix=f"build/{run}/"):
        for item in page.get("Contents", []):
            target = item["Key"].replace(f"build/{run}/", "published/", 1)
            client.copy_object(Bucket=bucket(), Key=target, CopySource={"Bucket": bucket(), "Key": item["Key"]})
    manifest = get_json(f"landing/{run}/manifest.json")
    put_json("landing/latest.json", manifest)  # last, so a run that failed halfway starts again next week
    boto3.client("sns").publish(TopicArn=os.environ["TOPIC"], Subject=f"Sunday to Thursday, week of {run}"[:100], Message=message(event, moved))
    return {"run": run, "changed_numbers": len(moved)}
