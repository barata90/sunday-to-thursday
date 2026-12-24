"""The AWS pipeline, without an AWS account.

The CDK stack is synthesised and linted. Then the state machine from that template is run by moto's Step Functions interpreter,
and each Lambda call starts the real function in a fresh process, with the environment that the template gives it.
"""

import gzip
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pytest

pytest.importorskip("aws_cdk")
pytest.importorskip("moto")

import aws_cdk as cdk
import boto3
from aws_cdk.assertions import Match, Template
from stack import BudgetStack, WeekStack

from week.paths import ROOT, SNAPSHOT

REGION, ACCOUNT = "me-central-1", "123456789012"


@pytest.fixture(scope="module")
def template() -> Template:
    app = cdk.App()
    return Template.from_stack(WeekStack(app, "Week", email="reader@example.com", env=cdk.Environment(region=REGION)))


def test_cloudformation_lint_finds_nothing(template, tmp_path):
    app = cdk.App()
    budget = Template.from_stack(BudgetStack(app, "Budget", email="reader@example.com", env=cdk.Environment(region="us-east-1")))
    files = []
    for name, part in (("week", template), ("budget", budget)):
        files.append(tmp_path / f"{name}.json")
        files[-1].write_text(json.dumps(part.to_json()))
    # W3005 only says that CDK writes some dependencies twice
    done = subprocess.run([Path(sys.executable).with_name("cfn-lint"), "--ignore-checks", "W3005", "--", *files], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout


def test_it_starts_on_saturday_evening_in_doha(template):
    template.has_resource_properties(
        "AWS::Scheduler::Schedule", {"ScheduleExpression": "cron(0 20 ? * SAT *)", "ScheduleExpressionTimezone": "Asia/Qatar", "State": "ENABLED"}
    )


def test_the_bucket_is_private_and_keeps_old_versions(template):
    template.has_resource_properties(
        "AWS::S3::Bucket",
        {
            "PublicAccessBlockConfiguration": {"BlockPublicAcls": True, "BlockPublicPolicy": True, "IgnorePublicAcls": True, "RestrictPublicBuckets": True},
            "VersioningConfiguration": {"Status": "Enabled"},
        },
    )
    template.has_resource_properties(
        "AWS::S3::BucketPolicy",
        {"PolicyDocument": {"Statement": Match.array_with([Match.object_like({"Effect": "Deny", "Condition": {"Bool": {"aws:SecureTransport": "false"}}})])}},
    )


def test_no_function_may_do_more_than_its_job(template):
    """Only tracing and log delivery may name every resource. Those two services know no other way."""
    for policy in template.find_resources("AWS::IAM::Policy").values():
        for statement in policy["Properties"]["PolicyDocument"]["Statement"]:
            names = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
            assert "*" not in names
            if statement["Resource"] == "*":
                assert all(n.startswith(("xray:", "logs:")) for n in names), names


def test_no_secret_is_written_down(template):
    assert "PRIVATE KEY" not in json.dumps(template.to_json())
    for secret in template.find_resources("AWS::SecretsManager::Secret").values():
        assert "SecretString" not in secret["Properties"]


# ---- running the state machine


class Portal(BaseHTTPRequestHandler):
    """Stands in for data.gov.qa."""

    files: dict[str, bytes] = {}

    def do_GET(self):
        body = next((b for name, b in self.files.items() if f"/{name}/" in self.path), None)
        self.send_response(200 if body else 503)
        self.end_headers()
        self.wfile.write(body or b"busy")

    def log_message(self, *_):
        pass


def csv(frame: pd.DataFrame) -> bytes:
    out = io.StringIO()
    frame.to_csv(out, index=False)
    return out.getvalue().encode()


@pytest.fixture(scope="module")
def deals() -> pd.DataFrame:
    return pd.read_csv(SNAPSHOT / "property_deals.csv.gz")


@pytest.fixture
def cloud(template, monkeypatch, tmp_path):
    """A small AWS: bucket, topic, four functions and the state machine, all from the template."""
    from moto.awslambda.models import LambdaFunction
    from moto.server import ThreadedMotoServer
    from moto.sns.models import sns_backends

    portal = ThreadingHTTPServer(("127.0.0.1", 0), Portal)
    threading.Thread(target=portal.serve_forever, daemon=True).start()
    moto = ThreadedMotoServer(port=0)
    moto.start()
    host, port = moto.get_host_and_port()
    for key, value in {
        "AWS_ENDPOINT_URL": f"http://{host}:{port}",
        "MOTO_PORT": str(port),  # where the interpreter looks for the functions
        "AWS_ACCESS_KEY_ID": "test",
        "AWS_SECRET_ACCESS_KEY": "test",
        "AWS_DEFAULT_REGION": REGION,
        "NO_PROXY": "127.0.0.1,localhost",
        "no_proxy": "127.0.0.1,localhost",
    }.items():
        monkeypatch.setenv(key, value)

    import urllib.request

    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for path, body in (("reset", b""), ("config", json.dumps({"stepfunctions": {"execute_state_machine": True}}).encode())):
        direct.open(urllib.request.Request(f"http://{host}:{port}/moto-api/{path}", data=body, method="POST")).close()

    resources = template.to_json()["Resources"]
    s3, sns = boto3.client("s3"), boto3.client("sns")
    s3.create_bucket(Bucket="files", CreateBucketConfiguration={"LocationConstraint": REGION})
    topic = sns.create_topic(Name="readers")["TopicArn"]
    called: list[str] = []

    def run(function, event):
        """What Lambda would do: a new process, the handler from the template, and the environment from the template."""
        spec = resources[function.function_name]
        module = spec["Properties"]["ImageConfig"]["Command"][0].rsplit(".", 1)[0]
        called.append(module.split(".")[1])
        given = {k: {"BUCKET": "files", "TOPIC": topic}.get(k, v) for k, v in spec["Properties"]["Environment"]["Variables"].items()}
        given = {k: v for k, v in given.items() if k != "SNOWFLAKE_SECRET"} | {"WEEK_TARGET": "local"}  # the emulator instead of an account
        environment = os.environ | given | {"WEEK_HOME": str(tmp_path / "home"), "PYTHONPATH": f"{ROOT}:{ROOT / 'aws'}", "PYTHONWARNINGS": "ignore"}
        environment |= {"WEEK_PORTAL": f"http://127.0.0.1:{portal.server_port}", "WEEK_PATIENCE": "0"}
        code = f"import json, sys; from {module} import handler; r = handler(json.load(sys.stdin)); print('\\n' + json.dumps(r))"
        done = subprocess.run([sys.executable, "-c", code], input=json.dumps(event), capture_output=True, text=True, env=environment, cwd=tmp_path)
        if done.returncode:
            print(module, done.stderr[-1500:])  # pytest shows it when the test fails
            error = done.stderr.strip().splitlines()[-1]
            return json.dumps({"errorMessage": error, "errorType": "Exception"}), True, done.stderr
        return done.stdout.strip().splitlines()[-1], False, ""

    monkeypatch.setattr(LambdaFunction, "_invoke_lambda", run)
    role = boto3.client("iam").create_role(RoleName="any", AssumeRolePolicyDocument="{}")["Role"]["Arn"]
    package = io.BytesIO()
    import zipfile

    with zipfile.ZipFile(package, "w") as archive:
        archive.writestr("handler.py", "")
    arns = {}
    for name, resource in resources.items():
        if resource["Type"] == "AWS::Lambda::Function":
            made = boto3.client("lambda").create_function(
                FunctionName=name, Runtime="python3.12", Role=role, Handler="handler.handler", Code={"ZipFile": package.getvalue()}
            )
            arns[name] = made["FunctionArn"]

    machine = next(r for r in resources.values() if r["Type"] == "AWS::StepFunctions::StateMachine")
    definition = json.loads(resolve(machine["Properties"]["DefinitionString"], arns, topic))
    for state in definition["States"].values():
        for retry in state.get("Retry", []):
            retry["IntervalSeconds"], retry["BackoffRate"] = 1, 1.0  # the same number of tries, without the waiting
    states = boto3.client("stepfunctions")
    arn = states.create_state_machine(name="week", definition=json.dumps(definition), roleArn=role)["stateMachineArn"]

    class Cloud:
        def __init__(self):
            self.s3, self.called = s3, called

        def run(self, wait: int = 300) -> str:
            called.clear()
            started = states.start_execution(stateMachineArn=arn, name=uuid4().hex, input="{}")["executionArn"]
            for _ in range(wait * 2):
                status = states.describe_execution(executionArn=started)["status"]
                if status != "RUNNING":
                    if status == "FAILED":
                        print(json.dumps(states.get_execution_history(executionArn=started)["events"][-6:], default=str)[-3000:])
                    return status
                time.sleep(0.5)
            raise TimeoutError(called)

        def messages(self) -> list[tuple[str, str]]:
            return [(n[2], n[1]) for n in sns_backends[ACCOUNT][REGION].topics[topic].sent_notifications]

        def put(self, key: str, body: bytes) -> None:
            s3.put_object(Bucket="files", Key=key, Body=body)

        def read(self, key: str):
            return json.loads(s3.get_object(Bucket="files", Key=key)["Body"].read())

        def keys(self, prefix: str) -> list[str]:
            return [i["Key"] for i in s3.list_objects_v2(Bucket="files", Prefix=prefix).get("Contents", [])]

    yield Cloud()
    moto.stop()
    portal.shutdown()


def resolve(value, arns: dict[str, str], topic: str) -> str:
    """Turn the CloudFormation functions in the definition into the text that AWS would see."""
    if isinstance(value, str):
        return value
    if "Fn::Join" in value:
        glue, parts = value["Fn::Join"]
        return glue.join(resolve(p, arns, topic) for p in parts)
    if "Fn::GetAtt" in value:
        return arns[value["Fn::GetAtt"][0]]
    return {"AWS::Partition": "aws"}.get(value["Ref"], topic)


def earlier(cloud, deals: pd.DataFrame, days: int = 60) -> pd.DataFrame:
    """Put last run's file in the bucket: the same register, as it was some weeks ago."""
    on = pd.to_datetime(deals["registration_date"])
    old = deals[~(on > on.max() - pd.Timedelta(days=days))]
    cloud.put("landing/2026-09-26/property_deals.csv.gz", gzip.compress(csv(old)))
    cloud.put(
        "landing/latest.json",
        json.dumps({"sha256": {"property_deals": "old"}, "files": {"property_deals": "landing/2026-09-26/property_deals.csv.gz"}}).encode(),
    )
    return old


@pytest.mark.slow
def test_a_good_week_is_published_and_the_next_run_has_nothing_to_do(cloud, deals):
    earlier(cloud, deals)
    Portal.files = {"weekly-real-estates-sales-bulletin": csv(deals), "license0": gzip.decompress((SNAPSHOT / "licences.csv.gz").read_bytes())}
    assert cloud.run() == "SUCCEEDED"
    assert cloud.called == ["fetch", "gate", "build", "publish"]

    site = json.loads((ROOT / "site" / "src" / "data" / "claims.json").read_text())
    published = cloud.read("published/json/claims.json")
    assert {k: v["display"] for k, v in published.items()} == {k: v["display"] for k, v in site.items()}
    assert len(cloud.keys("published/tables/")) >= 25

    [(subject, text)] = cloud.messages()
    assert re.match(r"Sunday to Thursday, week of \d{4}-\d\d-\d\d$", subject)
    assert "New property types: Hotel apartments" in text and "No sales at all in the week of 13 September 2026" in text

    assert cloud.run() == "SUCCEEDED"
    assert cloud.called == ["fetch"]
    assert len(cloud.messages()) == 1


def test_a_file_in_square_feet_never_reaches_the_warehouse(cloud, deals):
    old = earlier(cloud, deals)
    wrong = deals.copy()
    fresh = pd.to_datetime(wrong["registration_date"]) > pd.to_datetime(old["registration_date"]).max()
    wrong["area_square_meters"] = wrong["area_square_meters"].astype(float)
    wrong.loc[fresh, "area_square_meters"] *= 10.764
    Portal.files = {"weekly-real-estates-sales-bulletin": csv(wrong), "license0": b"first_issuedate,licences\n"}
    assert cloud.run() == "FAILED"
    assert cloud.called == ["fetch", "gate"]
    [(subject, text)] = cloud.messages()
    assert subject == "Sunday to Thursday was not updated" and "Check the units" in text
    assert cloud.keys("published/") == []
    assert cloud.read("landing/latest.json")["sha256"]["property_deals"] == "old"  # next week it is tried again


def test_when_the_portal_is_down_it_tries_five_times_and_then_tells_somebody(cloud):
    Portal.files = {}
    assert cloud.run() == "FAILED"
    assert cloud.called == ["fetch"] * 5
    assert cloud.messages()[0][0] == "Sunday to Thursday was not updated"
