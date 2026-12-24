# The live report in NusaBI

NusaBI is a business intelligence tool I built. It runs in the browser on DuckDB, with a data model, a measure language close to
DAX, and cross-filtering. Its source is in a private repository, and I am happy to walk you through it. The built app is in
`site/public/report`, so you can use it here without an account: open `/report` on the site and press "Edit this report".

`report.py` writes the report the way NusaBI would save it: 16 tables, their relationships, the measures, the pages, and the data.

```bash
python -m week build      # the tables
python -m nusabi.report   # the report
```

## What NusaBI learned for this project

* **A reading mode for published reports.** When `publish.json` stands next to the app, the named report opens at once with a
  short header, its pages as tabs, one line that says which filter is active, and a PDF button. "Edit this report" opens the full
  editor, and nothing a reader changes there touches the published file.
* **Two new visuals.** A text block, and a calendar with one square per week that gives weeks without data their own colour.
* **Two new functions in the measure language.** `MEDIAN` and `MEDIANX`.
* **Charts that point at the answer.** One highlighted bar or line with the rest in grey, a reference line, names at the end of
  the lines, a range band, a line of equality in scatter plots, a colour scale that follows the palette, and quarters and months
  written as such on the axis.
* **Key figures** with a comparison in words, and a palette named Doha that passes the usual checks for colour blindness.
* **A layout for phones.** One column, and fewer numbers inside dense charts.
* **Patience with a bad connection.** A report page asks for 10 files instead of 31, and each one is asked for again when it
  fails. Browsers differ here: Chrome 153 never asks again for a script that failed once, Chrome 159 does. So the app downloads
  a script first and imports it only when it has arrived. A test refuses every file once, in both versions.

The 897 unit tests and 57 browser tests of NusaBI pass with these additions.
