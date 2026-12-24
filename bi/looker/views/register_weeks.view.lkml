# One row per week, and whether the register has any sale in it.
view: register_weeks {
  sql_table_name: CLEAN.REGISTER_WEEKS ;;

  dimension: week_of {
    label: "Week of"
    type: date
    convert_tz: no
    datatype: date
    sql: ${TABLE}.WEEK_START ;;
  }

  dimension: properties {
    label: "Properties"
    type: number
    sql: ${TABLE}.PROPERTIES ;;
  }

  dimension: status {
    label: "Status"
    type: string
    sql: ${TABLE}.STATUS ;;
  }

  # Do not add up a quarter that has one of these weeks in it.
  measure: missing_weeks {
    label: "Weeks missing"
    description: "Weeks since 2020 without a single sale in the open file and without a holiday to explain it."
    group_label: "Leadership"
    type: number
    sql: COUNT(CASE WHEN ${status} = 'missing from the file' THEN ${status} END) ;;
    value_format: "#,##0"
  }
}
