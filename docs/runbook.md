# Runbook for Saturday evening

For the person who gets the message. The same steps exist twice:

* **On GitHub**, where they run every Saturday ([`saturday.yml`](../.github/workflows/saturday.yml)). A good week ends with a pull request that lists every changed number, and a refused file ends with an issue. Nothing goes live until a person merges.
* **On AWS** with Snowflake, as code in [`aws/`](../aws). It was tested in an emulator and has not run on a paid account yet. The rest of this page describes this version, and the table of messages is the same for both.

A new repository does not let actions open pull requests. Allow it once under Settings, Actions, General, "Allow GitHub Actions to create and approve pull requests". Until then the job opens an issue that names the branch. GitHub also switches a schedule off when a public repository had no change for sixty days.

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
