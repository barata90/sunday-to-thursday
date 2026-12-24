# One definition, four business intelligence tools

Seventeen key figures are defined once, in [`kpis.yaml`](kpis.yaml): what is counted, which rows, the owner, and the decision the
number serves. `python -m bi.build` writes each of them as a measure for four tools.

| Tool | What you get | How to open it | How it was checked |
| --- | --- | --- | --- |
| **NusaBI** (built by me) | The live report on the site, in DAX | Open `/report` on the site | A browser test reads every key figure from the page |
| **Power BI** | [`power-bi/Week.pbip`](power-bi): a model in TMDL and a report of six pages in PBIR | Power BI Desktop, then Refresh. It reads the Parquet files on the site, so no account is needed | Read back and validated with Microsoft's Tabular Object Model, and against Microsoft's JSON schemas. The DAX is the same text that NusaBI runs |
| **Tableau** | [`tableau/week.twbx`](tableau): a dashboard with its data inside | Tableau Desktop or the free Tableau Public | Validated against Tableau's own schema. Every formula was run on the extract inside the file |
| **Looker** | [`looker/`](looker): a model, eight views and a dashboard in LookML | A Looker project with a connection named `week_snowflake` | Parsed, and every measure was run on the warehouse |

All of them have to give the number that the site publishes. `tests/test_bi.py` compares them, key figure by key figure.

I have not opened the files in Power BI Desktop, Tableau or Looker themselves, because none of the three runs on the machine
where this was built. The checks above are the closest you can get without them.

The comparison has already paid for itself. The first version of the report left out 1,043 sales that have no date, and its total
of money that was never paid was too low by QAR 0.4 billion. The test found it before a reader could.
