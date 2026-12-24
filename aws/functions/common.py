"""Small helpers shared by the four functions."""

import json
import os
import shutil
from pathlib import Path

import boto3

HOME = Path("/tmp/week") if os.environ.get("AWS_LAMBDA_FUNCTION_NAME") else Path(os.environ.get("WEEK_HOME", "/tmp/week"))
CODE = Path(os.environ.get("LAMBDA_TASK_ROOT") or Path(__file__).resolve().parents[2])


def bucket() -> str:
    return os.environ["BUCKET"]


def s3():
    return boto3.client("s3")


def put_json(key: str, content) -> None:
    s3().put_object(Bucket=bucket(), Key=key, Body=json.dumps(content, ensure_ascii=False, indent=1).encode(), ContentType="application/json")


def get_json(key: str, default=None):
    client = s3()
    try:
        return json.loads(client.get_object(Bucket=bucket(), Key=key)["Body"].read())
    except client.exceptions.NoSuchKey:
        return default


def workshop() -> Path:
    """A copy of the SQL and the small open files in the only folder that a Lambda may write to."""
    os.environ["WEEK_HOME"] = str(HOME)
    for part in ("sql", "data/snapshot"):
        shutil.copytree(CODE / part, HOME / part, dirs_exist_ok=True)
    shutil.copy2(CODE / "data" / "official_totals.csv", HOME / "data" / "official_totals.csv")
    return HOME
