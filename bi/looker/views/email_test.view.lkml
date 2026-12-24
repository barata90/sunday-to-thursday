# 64,000 shoppers, counted in groups with the same email, history, visit and spending.
view: email_test {
  sql_table_name: CLEAN.EMAIL_CELLS ;;

  dimension: email {
    label: "Email"
    type: string
    sql: ${TABLE}.EMAIL ;;
  }

  dimension: bought_before {
    label: "Bought before"
    type: string
    sql: ${TABLE}.BOUGHT_BEFORE ;;
  }

  dimension: visited {
    label: "Visited"
    type: number
    sql: ${TABLE}.VISITED ;;
  }

  dimension: bought {
    label: "Bought"
    type: number
    sql: ${TABLE}.BOUGHT ;;
  }

  dimension: spend {
    label: "Spend"
    type: number
    sql: ${TABLE}.SPEND ;;
  }

  dimension: customers {
    label: "Customers"
    type: number
    sql: ${TABLE}.CUSTOMERS ;;
  }

  # Send it if this is higher than the cost of 1,000 emails.
  measure: men_per_1000 {
    label: "The men's email, per 1,000 shoppers"
    description: "Extra sales in two weeks from 1,000 shoppers who got the men's email, against 1,000 who got none."
    group_label: "Product and marketing"
    type: number
    sql: 1000 * (SUM(CASE WHEN ${email} = 'Men''s email' THEN ${spend} * ${customers} END) / NULLIF(SUM(CASE WHEN ${email} = 'Men''s email' THEN ${customers} END), 0) - SUM(CASE WHEN ${email} = 'No email' THEN ${spend} * ${customers} END) / NULLIF(SUM(CASE WHEN ${email} = 'No email' THEN ${customers} END), 0)) ;;
    value_format: "\"$\"#,##0"
  }

  # Send the other one while this is lower.
  measure: women_per_1000 {
    label: "The women's email, per 1,000 shoppers"
    description: "Extra sales in two weeks from 1,000 shoppers who got the women's email, against 1,000 who got none."
    group_label: "Product and marketing"
    type: number
    sql: 1000 * (SUM(CASE WHEN ${email} = 'Women''s email' THEN ${spend} * ${customers} END) / NULLIF(SUM(CASE WHEN ${email} = 'Women''s email' THEN ${customers} END), 0) - SUM(CASE WHEN ${email} = 'No email' THEN ${spend} * ${customers} END) / NULLIF(SUM(CASE WHEN ${email} = 'No email' THEN ${customers} END), 0)) ;;
    value_format: "\"$\"#,##0"
  }

  # Tells how small an effect the test could still see.
  measure: rows_email {
    label: "Shoppers in the test"
    description: "Customers who bought in the year before and were put in one of three groups by chance."
    group_label: "Product and marketing"
    type: number
    sql: SUM(${customers}) ;;
    value_format: "#,##0"
  }
}
