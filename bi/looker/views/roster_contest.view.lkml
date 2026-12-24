# Three ways to plan the counters for Ramadan, tried on 12 past years.
view: roster_contest {
  sql_table_name: MART.RAMADAN_CONTEST ;;

  dimension: ramadan {
    label: "Ramadan"
    type: number
    sql: ${TABLE}.RAMADAN ;;
  }

  dimension: plan {
    label: "Plan"
    type: string
    sql: ${TABLE}.PLAN ;;
  }

  dimension: miss {
    label: "Miss"
    type: number
    sql: ${TABLE}.MISS ;;
  }

  # Copying last year's roster misses by more. Plan from the moon, not from the date.
  measure: moon_miss {
    label: "Wrong day, counted from Ramadan"
    description: "Average distance between planned and real visitors per day when weeks are counted from Ramadan."
    group_label: "Operations"
    type: number
    sql: AVG(CASE WHEN ${plan} = 'counted from Ramadan' THEN ${miss} END) ;;
    value_format: "0%"
  }
}
