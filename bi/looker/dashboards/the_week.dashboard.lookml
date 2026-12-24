- dashboard: the_week
  title: The week in key figures
  layout: newspaper
  preferred_viewer: dashboards-next
  elements:
  - name: list_hit
    title: "Stopped, of 100 on this list"
    note_text: "Keep calling from the list as long as it finds more of them than calling the biggest customers."
    note_state: expanded
    note_display: below
    model: week
    explore: backtest
    type: single_value
    fields: [backtest.list_hit]
    row: 0
    col: 0
    width: 6
    height: 4
  - name: biggest_hit
    title: "Stopped, of 100 biggest"
    note_text: "The yardstick for the list."
    note_state: expanded
    note_display: below
    model: week
    explore: backtest
    type: single_value
    fields: [backtest.biggest_hit]
    row: 0
    col: 6
    width: 6
    height: 4
  - name: list_per_call
    title: "At stake per call, this list"
    note_text: "The most that a call can be worth. If a call costs more than the part of it that calls can save, stop calling."
    note_state: expanded
    note_display: below
    model: week
    explore: backtest
    type: single_value
    fields: [backtest.list_per_call]
    row: 0
    col: 12
    width: 6
    height: 4
  - name: men_per_1000
    title: "The men's email, per 1,000 shoppers"
    note_text: "Send it if this is higher than the cost of 1,000 emails."
    note_state: expanded
    note_display: below
    model: week
    explore: email_test
    type: single_value
    fields: [email_test.men_per_1000]
    row: 0
    col: 18
    width: 6
    height: 4
  - name: women_per_1000
    title: "The women's email, per 1,000 shoppers"
    note_text: "Send the other one while this is lower."
    note_state: expanded
    note_display: below
    model: week
    explore: email_test
    type: single_value
    fields: [email_test.women_per_1000]
    row: 4
    col: 0
    width: 6
    height: 4
  - name: rows_email
    title: "Shoppers in the test"
    note_text: "Tells how small an effect the test could still see."
    note_state: expanded
    note_display: below
    model: week
    explore: email_test
    type: single_value
    fields: [email_test.rows_email]
    row: 4
    col: 6
    width: 6
    height: 4
  - name: range_kept
    title: "Sold inside the range"
    note_text: "The range promises 80%. Well below that, stop using it. Well above, it is wider than it has to be."
    note_state: expanded
    note_display: below
    model: week
    explore: price_test
    type: single_value
    fields: [price_test.range_kept]
    row: 4
    col: 12
    width: 6
    height: 4
  - name: land_miss
    title: "Typical miss, land"
    note_text: "Good enough to check an offer for land."
    note_state: expanded
    note_display: below
    model: week
    explore: price_test
    type: single_value
    fields: [price_test.land_miss]
    row: 4
    col: 18
    width: 6
    height: 4
  - name: house_miss
    title: "Typical miss, houses"
    note_text: "Use the range to choose what a valuer sees first, not instead of the valuer."
    note_state: expanded
    note_display: below
    model: week
    explore: price_test
    type: single_value
    fields: [price_test.house_miss]
    row: 8
    col: 0
    width: 6
    height: 4
  - name: ramadan_start_load
    title: "Early Ramadan"
    note_text: "Fewer visitors, but see the next line before cutting counters."
    note_state: expanded
    note_display: below
    model: week
    explore: ramadan_season
    type: single_value
    fields: [ramadan_season.ramadan_start_load]
    row: 8
    col: 6
    width: 6
    height: 4
  - name: busier_per_hour
    title: "Busier per open hour"
    note_text: "Do not cut the counters in Ramadan."
    note_state: expanded
    note_display: below
    model: week
    explore: ramadan_season
    type: single_value
    fields: [ramadan_season.busier_per_hour]
    row: 8
    col: 12
    width: 6
    height: 4
  - name: ramadan_peak_load
    title: "The busiest week"
    note_text: "Allow no leave before this week is over."
    note_state: expanded
    note_display: below
    model: week
    explore: ramadan_season
    type: single_value
    fields: [ramadan_season.ramadan_peak_load]
    row: 8
    col: 18
    width: 6
    height: 4
  - name: moon_miss
    title: "Wrong day, counted from Ramadan"
    note_text: "Copying last year's roster misses by more. Plan from the moon, not from the date."
    note_state: expanded
    note_display: below
    model: week
    explore: roster_contest
    type: single_value
    fields: [roster_contest.moon_miss]
    row: 12
    col: 0
    width: 6
    height: 4
  - name: land_2026_on_2024
    title: "Land price on 2024"
    note_text: "The market is up by a moderate amount. Plan with this, not with the plain average."
    note_state: expanded
    note_display: below
    model: week
    explore: land_compared
    type: single_value
    fields: [land_compared.land_2026_on_2024]
    row: 12
    col: 6
    width: 6
    height: 4
  - name: land_2026_on_2025
    title: "Land price on 2025"
    note_text: "Shows whether the rise goes on."
    note_state: expanded
    note_display: below
    model: week
    explore: land_compared
    type: single_value
    fields: [land_compared.land_2026_on_2025]
    row: 12
    col: 12
    width: 6
    height: 4
  - name: never_paid
    title: "Counted but never paid"
    note_text: "Compare a total only with a total that was counted the same way."
    note_state: expanded
    note_display: below
    model: week
    explore: property_sales
    type: single_value
    fields: [property_sales.never_paid]
    row: 12
    col: 18
    width: 6
    height: 4
  - name: missing_weeks
    title: "Weeks missing"
    note_text: "Do not add up a quarter that has one of these weeks in it."
    note_state: expanded
    note_display: below
    model: week
    explore: register_weeks
    type: single_value
    fields: [register_weeks.missing_weeks]
    row: 16
    col: 0
    width: 6
    height: 4
