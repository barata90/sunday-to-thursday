# The week in Excel

[`week.xlsx`](week.xlsx) answers the same five questions for people who work in Excel. Type into the yellow cells and everything follows. There are no macros and no links to other files.

| Sheet | What you can do with it |
| --- | --- |
| Call list | See the fifty calls and find out how many customers they must keep to pay for themselves |
| Email test | Read an A/B test, compare spending with a Welch test, and plan the size of the next one |
| Fair price | Choose a district in Qatar and get a price, a range and the real sales behind both |
| Ramadan roster | Turn visitors into counters for each week around Ramadan 2027 |
| Market | Compare months, the price index, and the official totals with the open file |
| Checks | Twelve results of these formulas next to the numbers from the pipeline |

`python -m excel.build` writes the workbook from the warehouse and lets LibreOffice work out its 13,791 formulas, so that a preview shows results as well. The first call list, the fair price and the test results come out the same as in Python and SQL, and `tests/test_excel.py` keeps it that way.
