# The name of the Snowflake connection as it is set up in Looker's admin pages.
connection: "week_snowflake"
label: "Sunday to Thursday"

include: "/views/*.view.lkml"
include: "/dashboards/*.dashboard.lookml"

# The pipeline runs once a week, on Saturday evening.
datagroup: saturday {
  sql_trigger: SELECT MAX(REGISTERED_ON) FROM CLEAN.DEALS ;;
  max_cache_age: "168 hours"
}

persist_with: saturday

explore: backtest {
  label: "Backtest"
  description: "What each way of choosing 50 customers would have found, on 40 past Sundays."
}

explore: email_test {
  label: "Email test"
  description: "64,000 shoppers, counted in groups with the same email, history, visit and spending."
}

explore: price_test {
  label: "Price test"
  description: "Every sale of the last twelve months with the range the method gave before it saw the price."
}

explore: ramadan_season {
  label: "Ramadan season"
  description: "Driving licences per open day in the weeks around Ramadan, against a normal day, average of 18 Ramadans."
}

explore: roster_contest {
  label: "Roster contest"
  description: "Three ways to plan the counters for Ramadan, tried on 12 past years."
}

explore: property_sales {
  label: "Property sales"
  description: "Every property sale in the register since 2020."
}

explore: land_compared {
  label: "Land compared"
  description: "Every sale of empty land, compared with the usual price of its own district."
}

explore: register_weeks {
  label: "Register weeks"
  description: "One row per week, and whether the register has any sale in it."
}
