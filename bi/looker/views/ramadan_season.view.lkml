# Driving licences per open day in the weeks around Ramadan, against a normal day, average of 18 Ramadans.
view: ramadan_season {
  sql_table_name: MART.RAMADAN_WEEKS ;;

  dimension: week_in_words {
    label: "Week in words"
    type: string
    sql: ${TABLE}.WEEK ;;
  }

  dimension: share_of_a_normal_day {
    label: "Share of a normal day"
    type: number
    sql: ${TABLE}.LOAD ;;
  }

  # Fewer visitors, but see the next line before cutting counters.
  measure: ramadan_start_load {
    label: "Early Ramadan"
    description: "Visitors per open day in the first two weeks of Ramadan, against a normal day of the same season."
    group_label: "Operations"
    type: number
    sql: AVG(CASE WHEN ${week_in_words} IN ('Ramadan week 1', 'Ramadan week 2') THEN ${share_of_a_normal_day} END) ;;
    value_format: "0%"
  }

  # Do not cut the counters in Ramadan.
  measure: busier_per_hour {
    label: "Busier per open hour"
    description: "The same visitors come in five open hours instead of seven."
    group_label: "Operations"
    type: number
    sql: AVG(CASE WHEN ${week_in_words} IN ('Ramadan week 1', 'Ramadan week 2') THEN ${share_of_a_normal_day} END) / (5 / 7) - 1 ;;
    value_format: "0%"
  }

  # Allow no leave before this week is over.
  measure: ramadan_peak_load {
    label: "The busiest week"
    description: "Visitors per open day in the fourth week after Eid, against a normal day."
    group_label: "Operations"
    type: number
    sql: MAX(${share_of_a_normal_day}) ;;
    value_format: "0%"
  }
}
