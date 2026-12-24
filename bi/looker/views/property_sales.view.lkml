# Every property sale in the register since 2020.
view: property_sales {
  sql_table_name: CLEAN.DEALS ;;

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

  dimension: kind {
    label: "Kind"
    type: string
    sql: ${TABLE}.KIND ;;
  }

  dimension: plot_m2 {
    label: "Plot m2"
    type: number
    sql: ${TABLE}.AREA_M2 ;;
  }

  dimension: paid_qar {
    label: "Paid QAR"
    type: number
    sql: ${TABLE}.PAID_QAR ;;
  }

  dimension: whole_value_qar {
    label: "Whole value QAR"
    type: number
    sql: ${TABLE}.WHOLE_QAR ;;
  }

  # Compare a total only with a total that was counted the same way.
  measure: never_paid {
    label: "Counted but never paid"
    description: "The weekly release counts the whole property even when only a share of it was sold."
    group_label: "Leadership"
    type: number
    sql: SUM(${whole_value_qar}) - SUM(${paid_qar}) ;;
    value_format: "\"QAR \"0.0,,,\" billion\""
  }
}
