# Method card: reading an A/B test

| | |
| --- | --- |
| **Answers** | What an email earned, whether matching it to the customer pays, and how large the next test has to be |
| **Code** | [`sql/21_monday.sql`](../../sql/21_monday.sql), [`week/monday.py`](../../week/monday.py), [`site/src/lib/test.ts`](../../site/src/lib/test.ts) |
| **Data** | MineThatData e-mail challenge (Kevin Hillstrom, 2008): 64,000 customers of an American clothing shop. No licence is stated, so only totals are kept in this repository |

## Steps

1. Check the draw: group sizes with a chi-square test, and the mix of past purchases across the groups.
2. Compare each email with no email. Welch's t test gives the difference and its 95% range for visits, purchases and sales.
3. Do the same within groups of past purchases.
4. Value each plan with the customers who, by chance, got what the plan would have sent them, weighted by one over the share of that email. Two thousand bootstrap draws give the range.
5. Simulate the habit of looking every day on customers who all got nothing.
6. Plan the next test with the usual formula for two shares, at 5% error and 80% power.

## What it assumes

* The draw was random and nobody got two emails. The checks give no reason to doubt it.
* One customer's email does not change what another one buys.
* Two weeks are long enough. Sales that were only brought forward would be counted as extra.

## Where it is weak

* About one customer in a hundred buys at all. The money per subgroup is a hint, not a finding. Visits carry more information.
* It is one campaign in America in 2008. The way to decide carries over, the size of the effect does not.

## House rules I would propose for every test

One main measure. Size and end date fixed before the start. One look at the end. Guardrails that stop the test for harm, not for success. The result is written down even when it is nothing.
