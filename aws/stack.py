"""The Saturday pipeline as code: one bucket, four functions, one state machine, one schedule, and somebody who gets told."""

from pathlib import Path

import aws_cdk as cdk
from aws_cdk import aws_budgets as budgets
from aws_cdk import aws_cloudwatch as cloudwatch
from aws_cdk import aws_cloudwatch_actions as actions
from aws_cdk import aws_ecr_assets as ecr_assets
from aws_cdk import aws_iam as iam
from aws_cdk import aws_lambda as lambda_
from aws_cdk import aws_logs as logs
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_scheduler as scheduler
from aws_cdk import aws_scheduler_targets as targets
from aws_cdk import aws_secretsmanager as secrets
from aws_cdk import aws_sns as sns
from aws_cdk import aws_sns_subscriptions as subscriptions
from aws_cdk import aws_stepfunctions as sfn
from aws_cdk import aws_stepfunctions_tasks as tasks
from constructs import Construct

ROOT = Path(__file__).resolve().parent.parent


class WeekStack(cdk.Stack):
    def __init__(self, scope: Construct, name: str, *, email: str | None = None, **more) -> None:
        super().__init__(scope, name, **more)

        self.bucket = s3.Bucket(
            self,
            "Files",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            versioned=True,
            removal_policy=cdk.RemovalPolicy.RETAIN,
            lifecycle_rules=[
                s3.LifecycleRule(prefix="build/", expiration=cdk.Duration.days(60), noncurrent_version_expiration=cdk.Duration.days(7)),
                s3.LifecycleRule(prefix="landing/", noncurrent_version_expiration=cdk.Duration.days(90)),
            ],
        )
        self.topic = sns.Topic(self, "Readers", display_name="Sunday to Thursday", enforce_ssl=True)
        if email:
            self.topic.add_subscription(subscriptions.EmailSubscription(email))
        # Created empty. The key pair of the Snowflake user goes in by hand, never through this file.
        self.secret = secrets.Secret(self, "SnowflakeKey", description="account, user and private_key of the Snowflake user WEEK_PIPELINE")

        image = {"directory": str(ROOT), "file": "aws/Dockerfile", "platform": ecr_assets.Platform.LINUX_AMD64}
        fetch = self.function("Fetch", "fetch", image, memory=512, minutes=5)
        gate = self.function("Gate", "gate", image, memory=1024, minutes=3)
        build = self.function("Build", "build", image, memory=4096, minutes=15, WEEK_TARGET="snowflake", SNOWFLAKE_SECRET=self.secret.secret_name)
        publish = self.function("Publish", "publish", image, memory=512, minutes=3, TOPIC=self.topic.topic_arn)

        # Each function gets the folders it needs and nothing else.
        self.bucket.grant_read(fetch, "landing/latest.json")
        self.bucket.grant_put(fetch, "landing/*")
        self.bucket.grant_read(gate, "landing/*")
        self.bucket.grant_put(gate, "landing/*")
        self.bucket.grant_read(build, "landing/*")
        self.bucket.grant_put(build, "build/*")
        self.bucket.grant_read(publish)
        self.bucket.grant_put(publish, "published/*")
        self.bucket.grant_put(publish, "landing/latest.json")
        self.secret.grant_read(build)
        self.topic.grant_publish(publish)

        self.machine = sfn.StateMachine(
            self,
            "Week",
            state_machine_name="sunday-to-thursday",
            definition_body=sfn.DefinitionBody.from_chainable(self.steps(fetch, gate, build, publish)),
            timeout=cdk.Duration.minutes(40),
            tracing_enabled=True,
            logs=sfn.LogOptions(destination=logs.LogGroup(self, "WeekLog", retention=logs.RetentionDays.THREE_MONTHS), level=sfn.LogLevel.ERROR),
        )
        scheduler.Schedule(
            self,
            "SaturdayEvening",
            description="Eight in the evening before the working week begins",
            schedule=scheduler.ScheduleExpression.cron(minute="0", hour="20", week_day="SAT", time_zone=cdk.TimeZone.of("Asia/Qatar")),
            target=targets.StepFunctionsStartExecution(self.machine, input=scheduler.ScheduleTargetInput.from_object({"started_by": "schedule"})),
            time_window=scheduler.TimeWindow.flexible(cdk.Duration.minutes(15)),
        )
        self.watch()
        self.snowflake_role()

    def function(self, name: str, module: str, image: dict, *, memory: int, minutes: int, **environment: str) -> lambda_.Function:
        return lambda_.DockerImageFunction(
            self,
            name,
            code=lambda_.DockerImageCode.from_image_asset(**image, cmd=[f"functions.{module}.handler"]),
            memory_size=memory,
            timeout=cdk.Duration.minutes(minutes),
            ephemeral_storage_size=cdk.Size.mebibytes(2048),
            environment={"BUCKET": self.bucket.bucket_name, **environment},
            log_group=logs.LogGroup(self, f"{name}Log", retention=logs.RetentionDays.THREE_MONTHS),
            tracing=lambda_.Tracing.ACTIVE,
        )

    def steps(self, fetch, gate, build, publish) -> sfn.IChainable:
        def call(name: str, function, tries: int = 2) -> tasks.LambdaInvoke:
            task = tasks.LambdaInvoke(self, name, lambda_function=function, payload_response_only=True, retry_on_service_exceptions=True)
            task.add_retry(errors=["States.TaskFailed"], max_attempts=tries, interval=cdk.Duration.seconds(60), backoff_rate=3)
            return task

        failed = sfn.Fail(self, "Stopped", error="WeekStopped", cause="Nothing was published. Last week's numbers stay up.")
        tell = tasks.SnsPublish(
            self,
            "Tell a person",
            topic=self.topic,
            subject="Sunday to Thursday was not updated",
            message=sfn.TaskInput.from_json_path_at("States.JsonToString($)"),
        ).next(failed)

        download = call("Fetch the files", fetch, tries=4)  # the portal is sometimes slow on a Saturday
        inspect = call("Check the contract", gate)
        work = call("Work out the week", build, tries=1)
        out = call("Publish and tell", publish)
        for task in (download, inspect, work, out):
            task.add_catch(tell, result_path="$.problem")

        nothing = sfn.Succeed(self, "Nothing new this week")
        is_new = sfn.Choice(self, "Is anything new?")
        is_good = sfn.Choice(self, "May we build on it?")
        build_it = is_good.when(sfn.Condition.boolean_equals("$.may_build", False), tell).otherwise(work.next(out))
        go_on = is_new.when(sfn.Condition.boolean_equals("$.is_new", False), nothing).otherwise(inspect.next(build_it))
        return download.next(go_on)

    def watch(self) -> None:
        """Two alarms. The second one matters more: a pipeline that never starts does not fail either."""
        broke = cloudwatch.Alarm(
            self,
            "RunFailed",
            metric=self.machine.metric_failed(period=cdk.Duration.hours(1)),
            threshold=1,
            evaluation_periods=1,
            treat_missing_data=cloudwatch.TreatMissingData.NOT_BREACHING,
            alarm_description="A Saturday run failed.",
        )
        silent = cloudwatch.Alarm(
            self,
            "NoRunThisWeek",
            metric=self.machine.metric_succeeded(period=cdk.Duration.days(1), statistic="Sum"),
            threshold=1,
            comparison_operator=cloudwatch.ComparisonOperator.LESS_THAN_THRESHOLD,
            evaluation_periods=7,
            datapoints_to_alarm=7,
            treat_missing_data=cloudwatch.TreatMissingData.BREACHING,
            alarm_description="No run has finished for seven days.",
        )
        for alarm in (broke, silent):
            alarm.add_alarm_action(actions.SnsAction(self.topic))

    def snowflake_role(self) -> None:
        """Snowflake reads the landing folder through this role. Its own account and id go in as context after DESC INTEGRATION."""
        trusted = self.node.try_get_context("snowflake_iam_user") or f"arn:aws:iam::{self.account}:root"
        external = self.node.try_get_context("snowflake_external_id") or "replace-after-desc-integration"
        role = iam.Role(self, "SnowflakeReads", role_name="sunday-to-thursday-snowflake", assumed_by=iam.ArnPrincipal(trusted), external_ids=[external])
        self.bucket.grant_read(role, "landing/*")
        cdk.CfnOutput(self, "SnowflakeRole", value=role.role_arn, description="Use this in snowflake/2_s3.sql")
        cdk.CfnOutput(self, "Bucket", value=self.bucket.bucket_name)


class BudgetStack(cdk.Stack):
    """AWS Budgets is not offered through CloudFormation in the Gulf regions, so it gets a stack of its own in Virginia."""

    def __init__(self, scope: Construct, name: str, *, email: str, limit: float = 5, **more) -> None:
        super().__init__(scope, name, **more)
        budgets.CfnBudget(
            self,
            "Monthly",
            budget=budgets.CfnBudget.BudgetDataProperty(
                budget_type="COST", time_unit="MONTHLY", budget_limit=budgets.CfnBudget.SpendProperty(amount=limit, unit="USD")
            ),
            notifications_with_subscribers=[
                budgets.CfnBudget.NotificationWithSubscribersProperty(
                    notification=budgets.CfnBudget.NotificationProperty(comparison_operator="GREATER_THAN", notification_type="FORECASTED", threshold=100),
                    subscribers=[budgets.CfnBudget.SubscriberProperty(address=email, subscription_type="EMAIL")],
                )
            ],
        )
