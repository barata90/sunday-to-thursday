/** The Sunday list as one query, for the wholesaler's file or for the visitor's own. Same steps as sql/20_sunday.sql. */
import type { AsyncDuckDBConnection } from '@duckdb/duckdb-wasm';

export interface Weight {
  input: string;
  weight: number;
}

export interface Late {
  customer: string;
  orders: number;
  last_order: string;
  usual_gap: number;
  silence: number;
  usual_90: number;
  chance: number;
}

const quote = (name: string) => `"${name.replaceAll('"', '""')}"`;
const text = (value: string) => `'${value.replaceAll("'", "''")}'`;

/** Any way of writing a date that a spreadsheet is likely to export. Day first, because that is how it is written in Qatar. */
export const asDate = (column: string) =>
  `COALESCE(TRY_CAST(${quote(column)} AS DATE), CAST(try_strptime(CAST(${quote(column)} AS VARCHAR), ['%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y', '%d/%m/%Y %H:%M', '%d/%m/%Y %H:%M:%S', '%m/%d/%Y', '%d %b %Y', '%d %B %Y']) AS DATE))`;
export const asAmount = (column: string) => `TRY_CAST(REPLACE(CAST(${quote(column)} AS VARCHAR), ',', '') AS DOUBLE)`;

/** `source` gives customer, day and amount. `today` is the morning of the call, or empty for the day after the last order. */
export function lateList(source: string, weights: Weight[], season: number, today?: string): string {
  const w = Object.fromEntries(weights.map((x) => [x.input, x.weight])) as Record<string, number>;
  const terms = ['lateness', 'log_orders', 'log_gap', 'log_silence', 'pace', 'unevenness'].map((name) => `${w[name]} * ${name}`).join(' + ');
  return `
WITH source AS (${source}),
clock AS (${today ? `SELECT CAST(${text(today)} AS DATE) AS today` : 'SELECT MAX(day) + 1 AS today FROM source'}),
days AS (
    SELECT customer, day, ROUND(SUM(amount), 2) AS sales FROM source, clock
    WHERE day < today AND day >= today - 365 GROUP BY customer, day
),
gaps AS (SELECT customer, day, day - LAG(day) OVER (PARTITION BY customer ORDER BY day) AS gap FROM days WHERE sales > 0),
rhythm AS (
    SELECT customer, COUNT(*) AS orders, MIN(day) AS first_order, MAX(day) AS last_order, AVG(gap) AS usual_gap, COALESCE(STDDEV(gap), 0) AS gap_spread
    FROM gaps GROUP BY customer HAVING COUNT(*) >= 4
),
money AS (SELECT customer, SUM(sales) AS sales_365, SUM(CASE WHEN day >= today - 90 THEN sales ELSE 0 END) AS sales_90 FROM days, clock GROUP BY customer),
known AS (
    SELECT r.*, today - last_order AS silence, sales_365 / GREATEST(today - first_order, 90) * 90 AS usual_90, GREATEST(sales_90, 0) AS sales_90
    FROM rhythm AS r JOIN money USING (customer), clock WHERE sales_365 > 0
),
inputs AS (
    SELECT *,
        LN(1 + silence / GREATEST(usual_gap, 1)) AS lateness, LN(orders) AS log_orders, LN(1 + usual_gap) AS log_gap, LN(1 + silence) AS log_silence,
        LEAST(GREATEST(LN((sales_90 + 1) / (usual_90 + 1)), -6), 3) AS pace, LEAST(gap_spread / GREATEST(usual_gap, 1), 4) AS unevenness
    FROM known
)
SELECT
    CAST(customer AS VARCHAR) AS customer, CAST(orders AS INTEGER) AS orders, CAST(last_order AS VARCHAR) AS last_order, CAST(usual_gap AS DOUBLE) AS usual_gap,
    CAST(silence AS INTEGER) AS silence, CAST(usual_90 AS DOUBLE) AS usual_90,
    CAST(1 / (1 + EXP(-(${w.constant} + ${w.season} * ${season} + ${terms}))) AS DOUBLE) AS chance
FROM inputs
WHERE silence >= usual_gap
ORDER BY chance * usual_90 DESC
LIMIT 50`;
}

export async function rows<T>(con: AsyncDuckDBConnection, sql: string): Promise<T[]> {
  const table = await con.query(sql);
  const names = table.schema.fields.map((f) => f.name);
  return table.toArray().map((row) => Object.fromEntries(names.map((n) => [n, typeof row[n] === 'bigint' ? Number(row[n]) : row[n]])) as T);
}
