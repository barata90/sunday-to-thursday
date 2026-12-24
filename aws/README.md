# AWS

The Saturday run as infrastructure in code, written with the AWS CDK in Python: S3, four Lambda functions from one container image, Step Functions, EventBridge Scheduler, SNS, Secrets Manager, CloudWatch alarms and a budget.

It has not been deployed to a paid account yet. [`tests/test_aws.py`](../tests/test_aws.py) builds the template, checks it with `cfn-lint`, and then runs the state machine from that same template in an emulator ([moto](https://github.com/getmoto/moto)). Every step starts the real function, on the real files. The numbers at the end are the ones on the site.

## Deploy it

You need an AWS account, Docker and Node.js for the CDK command line.

```bash
pip install -e ".[aws]"
cd aws
npx aws-cdk@latest deploy --all -c email=you@example.com
```

Then put `account`, `user` and `private_key` of the Snowflake user into the secret `SnowflakeKey`, and follow [`snowflake/2_s3.sql`](../snowflake/2_s3.sql) to let Snowflake read the bucket.

## Choices

* **Region me-central-1.** The Gulf region of AWS that is closest to Qatar.
* **Four small steps instead of one large one.** When something fails, the name of the step already says where to look.
* **A gate before the work.** The new file is compared with last week's before anything is built on it.
* **Each function may touch only its own folder.** The one that downloads cannot publish.
* **Two alarms.** One for a run that failed, one for a week without any run.
* **Cheap by design.** My estimate is about a dollar a month, most of it for the secret, the alarms and the stored image. A run needs only a few minutes of Lambda. The budget sends a message when the forecast passes five dollars.

What to do when a message arrives is in the [runbook](../docs/runbook.md).
