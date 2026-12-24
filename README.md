# Sunday to Thursday

**Five teams, five questions, one working week in Doha.** In Qatar the week runs from Sunday to Thursday. On each day one team asks a question, and this repository answers it with real data. On Saturday the pipeline runs.

**[Open the site](https://sunday-to-thursday.vercel.app)** · [Live report](https://sunday-to-thursday.vercel.app/report) · [The job ad, line by line](https://sunday-to-thursday.vercel.app/job-ad)

![The home page: a week of tear-off calendar leaves, one question on each](docs/images/home.webp)

| Day | Team | Question | Answer | Checked by |
| --- | --- | --- | --- | --- |
| Sunday | Commercial | Which fifty customers do we call? | The ones who are late by their own standards. 48 of 100 on that list stopped ordering. Among the 50 biggest customers it was 8 | `list_hit` `biggest_hit` |
| Monday | Product and marketing | Did the email work? | Yes. 1,000 emails brought $770 of extra sales. Matching the email to past purchases added nothing we could measure | `men_per_1000` |
| Tuesday | Finance | Is this a fair price? | A price, a range, and the real sales behind both. The range held for 80 of 100 sales it had never seen | `range_kept` |
| Wednesday | Operations | How many people do we need in Ramadan? | Not fewer. Visitors fall to 82%, but the doors are open for five hours instead of seven. The peak, 109%, comes a month after Eid | `ramadan_start_load` `ramadan_peak_load` |
| Thursday | Leadership | Is the market up or down? | Up. Land costs 6.5% more than in 2024 when like is compared with like | `land_2026_on_2024` |

The names in the last column are queries in [`sql/claims.sql`](sql/claims.sql). Every underlined number on the site is one of 92 such queries. Press it, read the SQL, and run it again in your own browser.

## Where to look

| If you want to see | Go to |
| --- | --- |
| SQL | [`sql/`](sql), about 700 lines in Snowflake's dialect: window functions, gaps, cohorts of Sundays, reconciliation |
| Python and statistics | [`week/`](week) and the five [notebooks](notebooks), one for each day |
| Business intelligence | [One catalogue of 17 key figures](bi), written out for NusaBI, Power BI, Tableau and Looker |
| Excel | [`excel/week.xlsx`](excel), 13,791 live formulas and no macros |
| Snowflake, AWS and other warehouses | [`snowflake/`](snowflake), [`aws/`](aws), [`warehouses/`](warehouses) |
| How I would work with a team | [Example briefs](docs/briefs), [method cards](docs/methods), [the first month](docs/working-with-teams.md), [what could run better](docs/better-processes.md) |
| What could be wrong | [Assumptions](docs/assumptions.md), [decisions](docs/decisions.md), and "How sure I am" on each page |

## Run it

You need Python 3.12 and nothing else. The Qatar data is in the repository, the rest is downloaded once.

```bash
pip install -e ".[dev]"
python -m week build        # five sources to 25 tables and 92 numbers, about a minute
python -m week check        # works all of them out again and compares
pytest -m "not slow"        # the tests
cd site && npm install && npm run dev
```

There is no database to install. The code talks to Snowflake through the official connector, and [fakesnow](https://github.com/tekumara/fakesnow) answers in its place. Set `WEEK_TARGET=snowflake` and the same code goes to a real account.

## What has run where

I want this to be clear, so that nobody is surprised in an interview.

| Part | Where it has run |
| --- | --- |
| The analysis, the site, the live report, the notebooks, the workbook | For real, on real data |
| The weekly update | On GitHub Actions. It fetches the new data on Saturday, runs the checks, and asks a person with a pull request or an issue |
| The published site | After every change a GitHub computer opens the public address: each page, the live report, and all 92 queries in the browser |
| Snowflake | On an emulator, through the official connector. Not on a paid account |
| AWS | The template was checked and the state machine ran in an emulator with the real functions. Not deployed |
| BigQuery | On an emulator |
| Databricks | On open-source Spark with the same SQL dialect |
| Power BI, Tableau, Looker | The files pass the checks of Microsoft and Tableau, and every formula was run on the data. I have not opened them in the programs themselves |

## How it is put together

```
data/        the open files from Qatar, and 25 official totals to check them against
sql/         raw to clean to mart, and claims.sql with every published number
week/        loading, the data contract, the statistics, the export
bi/          one catalogue of key figures, four tools
site/        Next.js. DuckDB runs in the browser, so there is no server to pay for
nusabi/      the live report, written for the BI tool I built
aws/  snowflake/  warehouses/   the same work on other people's computers
tests/       numbers, contract, pipeline, formulas, documents
```

## Limits

The customers and the email test come from Britain and America, because no company in Qatar publishes such data. They show the method. The size of an effect would have to be measured again on local data. The call list finds customers who are about to stop. Whether a call keeps them is unknown until somebody tests it. Driving licences stand in for visitors at a counter. And nothing here is advice to buy or sell property.

## Data and licence

The code is under the MIT licence. The data belongs to the Ministry of Justice and the Ministry of Interior of Qatar, Daqing Chen, geoBoundaries and Kevin Hillstrom, see [`data/README.md`](data/README.md). None of them has checked or endorsed this work.

Made by [Barata Amrin](https://www.linkedin.com/in/barata-a-81b051b6/), statistician.
