# Every sale of the last twelve months with the range the method gave before it saw the price.
view: price_test {
  sql_table_name: MART.PRICE_TEST ;;

  dimension: month {
    label: "Month"
    type: date
    convert_tz: no
    datatype: date
    sql: DATE_TRUNC('MONTH', ${TABLE}.REGISTERED_ON)::DATE ;;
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

  dimension: real_price_per_m2 {
    label: "Real price per m2"
    type: number
    sql: ${TABLE}.QAR_PER_M2 ;;
  }

  dimension: estimated_price_per_m2 {
    label: "Estimated price per m2"
    type: number
    sql: ${TABLE}.ESTIMATE ;;
  }

  dimension: miss {
    label: "Miss"
    type: number
    sql: ${TABLE}.MISS ;;
  }

  dimension: inside {
    label: "Inside"
    type: number
    sql: IFF(${TABLE}.INSIDE, 1, 0) ;;
  }

  # The range promises 80%. Well below that, stop using it. Well above, it is wider than it has to be.
  measure: range_kept {
    label: "Sold inside the range"
    description: "Share of land and houses sold at a price inside the range that was given before the sale."
    group_label: "Finance"
    type: number
    sql: AVG(CASE WHEN ${kind} <> 'Building' THEN ${inside} END) ;;
    value_format: "0.0%"
  }

  # Good enough to check an offer for land.
  measure: land_miss {
    label: "Typical miss, land"
    description: "Half of the plots sold closer to the estimate than this."
    group_label: "Finance"
    type: number
    sql: MEDIAN(CASE WHEN ${kind} = 'Land' THEN ${miss} END) ;;
    value_format: "0.0%"
  }

  # Use the range to choose what a valuer sees first, not instead of the valuer.
  measure: house_miss {
    label: "Typical miss, houses"
    description: "Half of the houses sold closer to the estimate than this. The register knows neither age nor condition."
    group_label: "Finance"
    type: number
    sql: MEDIAN(CASE WHEN ${kind} = 'House' THEN ${miss} END) ;;
    value_format: "0.0%"
  }
}
