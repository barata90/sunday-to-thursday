# Runbook for Saturday evening

For the person who gets the message. It describes the pipeline in [`aws/`](../aws) as it is written and tested. It has not run on a paid AWS account yet.

## A normal run

It starts at 20:00 in Doha and takes a few minutes.

1. **Fetch the files.** Download the two files from the open data portal and keep them in S3, by date.
2. **Is anything new?** If both files are the same as last week, the run ends here.
3. **Check the contract.** Compare the new file with the old one. Some findings stop the run, others only end up in the message.
4. **Work out the week.** Load into Snowflake, build the tables, run all 92 published queries.
5. **Publish and tell.** Copy the results and send a message that says what is new.

## When the message says that nothing was published

Last week's numbers stay up, so nobody has to hurry.

| The message names | What it means | What to do |
| --- | --- | --- |
| `same columns` | A column was renamed, added or removed | Look at the portal page. Change `sql/01_raw.sql` and the contract together, in one pull request |
| `history stays` | Rows of past months disappeared or changed | Do not build. Ask the publisher. The old files are in `landing/` by date |
| `prices are filled` | Many prices are empty | Wait a day and start the run again |
| `same units` | Prices jumped by a factor, for example riyal to thousand riyal | Compare ten rows by hand before you change anything |
| A name of a published number | The new data gives another answer than the site shows | Read the query under that name in `sql/claims.sql`. If the change is real, publish it with a sentence that explains it |
| A time-out in the first step | The portal is slow | The step has already tried four times. Start the run again in the morning |

## Start it again

```bash
aws stepfunctions start-execution --state-machine-arn <arn> --input '{"started_by": "a person", "run": "2026-12-26"}'
```

With the same `run` the same folder is used, so a second start does no harm.

## Go back one week

`published/` keeps old versions. In Snowflake the previous schema is one swap away, see [`snowflake/4_publish_safely.sql`](../snowflake/4_publish_safely.sql).

## Two alarms

* **A run failed.** Read the message above.
* **No run for seven days.** The schedule is off, or the account has a problem. This alarm exists because a pipeline that never starts does not fail either.
