# What each way of choosing 50 customers would have found, on 40 past Sundays.
view: backtest {
  sql_table_name: MART.SUNDAY_BACKTEST ;;

  dimension: sunday {
    label: "Sunday"
    type: date
    convert_tz: no
    datatype: date
    sql: ${TABLE}.SUNDAY ;;
  }

  dimension: method {
    label: "Method"
    type: string
    sql: ${TABLE}.METHOD ;;
  }

  dimension: called {
    label: "Called"
    type: number
    sql: ${TABLE}.CALLED ;;
  }

  dimension: stopped {
    label: "Stopped"
    type: number
    sql: ${TABLE}.STOPPED ;;
  }

  dimension: sales_at_stake {
    label: "Sales at stake"
    type: number
    sql: ${TABLE}.LOST_REACHED ;;
  }

  # Keep calling from the list as long as it finds more of them than calling the biggest customers.
  measure: list_hit {
    label: "Stopped, of 100 on this list"
    description: "Of 100 customers on the call list, how many ordered nothing in the 90 days after the Sunday."
    group_label: "Commercial"
    type: number
    sql: 100 * SUM(CASE WHEN ${method} = 'this list' THEN ${stopped} END) / NULLIF(SUM(CASE WHEN ${method} = 'this list' THEN ${called} END), 0) ;;
    value_format: "#,##0"
  }

  # The yardstick for the list.
  measure: biggest_hit {
    label: "Stopped, of 100 biggest"
    description: "The same count for the 50 customers with the highest sales, which is who gets called today."
    group_label: "Commercial"
    type: number
    sql: 100 * SUM(CASE WHEN ${method} = 'the 50 biggest' THEN ${stopped} END) / NULLIF(SUM(CASE WHEN ${method} = 'the 50 biggest' THEN ${called} END), 0) ;;
    value_format: "#,##0"
  }

  # The most that a call can be worth. If a call costs more than the part of it that calls can save, stop calling.
  measure: list_per_call {
    label: "At stake per call, this list"
    description: "Usual 90-day sales of the customers who then stopped, divided by all calls on the list."
    group_label: "Commercial"
    type: number
    sql: SUM(CASE WHEN ${method} = 'this list' THEN ${sales_at_stake} END) / NULLIF(SUM(CASE WHEN ${method} = 'this list' THEN ${called} END), 0) ;;
    value_format: "\"£\"#,##0"
  }
}
