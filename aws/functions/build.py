"""Step 3. Load the files into Snowflake, work out the week, and put the results next to each other in S3."""

import json
import os

from .common import bucket, put_json, s3, workshop


def key_file() -> None:
    """The private key of the Snowflake user lives in Secrets Manager. It is written to /tmp for the length of one run."""
    if "SNOWFLAKE_SECRET" in os.environ:
        import boto3

        secret = json.loads(boto3.client("secretsmanager").get_secret_value(SecretId=os.environ["SNOWFLAKE_SECRET"])["SecretString"])
        path = "/tmp/snowflake.p8"
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as file:
            file.write(secret["private_key"])
        os.environ |= {"SNOWFLAKE_ACCOUNT": secret["account"], "SNOWFLAKE_USER": secret["user"], "SNOWFLAKE_PRIVATE_KEY_FILE": path}


def handler(event: dict, _context=None) -> dict:
    home = workshop()
    run = event["run"]
    for name, key in event["files"].items():
        s3().download_file(bucket(), key, str(home / "data" / "snapshot" / f"{name}.csv.gz"))
    if os.environ.get("WEEK_TARGET") == "snowflake":
        key_file()
        os.environ["WEEK_S3_STAGE"] = f"@RAW.LANDING_S3/{run}"

    from week.build import build  # imported here, because week.paths reads WEEK_HOME once
    from week.paths import SITE_DATA, SITE_PUBLIC

    build()
    count = 0
    for folder, prefix in ((SITE_DATA, "json"), (SITE_PUBLIC, "tables")):
        for file in sorted(folder.iterdir()):
            s3().upload_file(str(file), bucket(), f"build/{run}/{prefix}/{file.name}")
            count += 1
    put_json(f"build/{run}/done.json", {"run": run, "files": count})
    return event | {"files_built": count}
