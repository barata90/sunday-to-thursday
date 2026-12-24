"""The statistics against textbook answers, other libraries, and simulations in which the truth is known."""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from week.monday import customers, fair_split, sample_size
from week.stats import bootstrap_median, false_discovery, weighted_median, welch
from week.sunday import HORIZON, known
from week.tuesday import Comparables
from week.wednesday import WEEKS, week_name


def test_welch_agrees_with_scipy():
    rng = np.random.default_rng(1)
    a, b = rng.exponential(2, 400), rng.normal(1.8, 1, 90)
    ours, theirs = welch(a, b), stats.ttest_ind(a, b, equal_var=False)
    low, high = theirs.confidence_interval()
    assert (ours.p, ours.low, ours.high) == pytest.approx((theirs.pvalue, low, high))


def test_weighted_median():
    values = np.array([5.0, 1.0, 3.0])
    assert weighted_median(values, np.ones(3)) == 3
    assert weighted_median(values, np.array([10.0, 1.0, 1.0])) == 5


def test_the_range_of_a_median_holds_the_truth_about_as_often_as_it_says():
    rng = np.random.default_rng(2)
    hits = 0
    for _ in range(300):
        low, high = bootstrap_median(rng.normal(0, 1, 60), rng, draws=300)
        hits += low <= 0 <= high
    assert 0.90 <= hits / 300 <= 0.99


def test_false_discoveries_stay_rare():
    """Nineteen districts in which nothing happened. An alarm in any of them should come up in about one of twenty years."""
    rng = np.random.default_rng(3)
    alarms = np.mean([false_discovery(rng.uniform(size=19)).any() for _ in range(2000)])
    assert 0.03 < alarms < 0.07


def test_the_planned_size_notices_the_change_four_times_out_of_five():
    n, rng = sample_size(0.48, -0.10), np.random.default_rng(4)
    a, b = rng.binomial(n, 0.48, 20_000) / n, rng.binomial(n, 0.38, 20_000) / n
    z = (a - b) / np.sqrt((a * (1 - a) + b * (1 - b)) / n)
    assert np.mean(z > 1.96) == pytest.approx(0.80, abs=0.015)


def test_the_groups_of_the_email_test_are_whole(warehouse, results):
    cells = warehouse.frame("SELECT * FROM CLEAN.EMAIL_CELLS")
    people = customers(cells)
    assert len(people) == results["rows"]["EMAIL_TEST"] == 64_000
    assert fair_split(people["email"].value_counts()) > 0.05


def test_looking_every_day_finds_winners_that_are_not_there(results):
    alarms = results["monday"]["false_alarms"]
    assert 0.03 < alarms["waiting"] < 0.07
    assert alarms["peeking"] > 3 * alarms["waiting"]


# ---- nobody looks into the future


def test_the_call_list_learns_only_from_sundays_that_are_over(warehouse):
    sundays = pd.date_range("2010-06-06", "2011-09-04", freq="7D")
    frame = pd.DataFrame({"sunday": sundays, "busy_then": 1.0, "busy_last_year": 2.0})
    for day in sundays[30:]:
        train, today = known(frame, day)
        assert (train["sunday"] + HORIZON <= day).all()
        assert (today["season"] == 2.0).all()  # the season of the coming weeks is not known yet, so last year's is used


def test_a_price_looks_only_at_earlier_sales(warehouse):
    c = Comparables(warehouse.frame("SELECT * FROM CLEAN.PRICES ORDER BY REGISTERED_ON, PRICE_ID"))
    for i in np.random.default_rng(5).integers(5000, len(c.prices), 200):
        rows = c.earlier(i, 80)
        assert (c.day[rows] < c.day[i]).all()
        assert (c.kind[rows] == c.kind[i]).all()


def test_the_price_range_keeps_its_promise(results):
    """Eight in ten was the promise. With 3,546 sales, chance alone moves it by about a point and a half."""
    assert results["tuesday"]["kept_land_and_houses"] == pytest.approx(0.80, abs=0.03)


def test_every_day_around_ramadan_has_one_week():
    start, end = pd.Timestamp("2027-02-08"), pd.Timestamp("2027-03-08")
    days = pd.date_range(start - pd.Timedelta(days=28), end + pd.Timedelta(days=49))
    names = [week_name(d, start, end) for d in days]
    assert None not in names and list(dict.fromkeys(names)) == WEEKS
    assert week_name(start - pd.Timedelta(days=1), start, end) == "the week before"
    assert week_name(end + pd.Timedelta(days=1), start, end) == "the week of Eid"
