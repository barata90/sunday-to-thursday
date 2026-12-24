# Every sale of empty land, compared with the usual price of its own district.
view: land_compared {
  sql_table_name: MART.LAND_COMPARED ;;

  dimension: registered_on {
    label: "Registered on"
    type: date
    convert_tz: no
    datatype: date
    sql: ${TABLE}.REGISTERED_ON ;;
  }

  dimension: municipality {
    label: "Municipality"
    type: string
    sql: ${TABLE}.MUNICIPALITY ;;
  }

  dimension: district {
    label: "District"
    type: string
    sql: ${TABLE}.DISTRICT ;;
  }

  dimension: qar_per_m2 {
    label: "QAR per m2"
    type: number
    sql: ${TABLE}.QAR_PER_M2 ;;
  }

  dimension: above_usual {
    label: "Above usual"
    type: number
    sql: ${TABLE}.ABOVE_USUAL ;;
  }

  # The market is up by a moderate amount. Plan with this, not with the plain average.
  measure: land_2026_on_2024 {
    label: "Land price on 2024"
    description: "Change in the price of empty land since 2024 when every plot is compared with the usual price of its own district."
    group_label: "Leadership"
    type: number
    sql: EXP(MEDIAN(CASE WHEN YEAR(${registered_on}) = 2026 THEN ${above_usual} END) - MEDIAN(CASE WHEN YEAR(${registered_on}) = 2024 THEN ${above_usual} END)) - 1 ;;
    value_format: "0.0%"
  }

  # Shows whether the rise goes on.
  measure: land_2026_on_2025 {
    label: "Land price on 2025"
    description: "The same comparison with the year before."
    group_label: "Leadership"
    type: number
    sql: EXP(MEDIAN(CASE WHEN YEAR(${registered_on}) = 2026 THEN ${above_usual} END) - MEDIAN(CASE WHEN YEAR(${registered_on}) = 2025 THEN ${above_usual} END)) - 1 ;;
    value_format: "0.0%"
  }
}
