# Notebooks

One for each working day. Each starts with the question, looks at the raw data, tests the answer, and ends by comparing its numbers with the ones on the site.

| Notebook | Methods you can see in it |
| --- | --- |
| [1 Sunday, customers](1_sunday_customers.ipynb) | Data checks, window functions in SQL, RFM and logistic regression against boosted trees, walk-forward backtest, block bootstrap |
| [2 Monday, experiment](2_monday_experiment.ipynb) | Randomisation check, Welch test, effects by group, inverse probability weighting, the cost of peeking, sample size |
| [3 Tuesday, prices](3_tuesday_prices.ipynb) | Label drift, weighted comparables, prediction ranges, comparison with a simple rule, where the method fails |
| [4 Wednesday, Ramadan](4_wednesday_ramadan.ipynb) | Moving seasons, t tests with a false discovery rate, forecasting contest, Wilcoxon test, Erlang C |
| [5 Thursday, market](5_thursday_market.ipynb) | Reconciliation with official totals, missing weeks, change of mix, like-for-like index with bootstrap ranges, multiple testing |

```bash
pip install -e ".[dev]"
python notebooks/run.py        # all of them, about half a minute
```

The sentences under the charts are written by the code from the numbers above them. When the data changes, they change too.
