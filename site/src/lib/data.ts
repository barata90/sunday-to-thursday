/** Everything the pages show was written by `python -m week build`. Nothing is typed in by hand. */
import claimsFile from '../data/claims.json' with { type: 'json' };
import contractFile from '../data/contract.json' with { type: 'json' };
import kpiFile from '../data/kpis.json' with { type: 'json' };
import mapFile from '../data/map.json' with { type: 'json' };
import mondayFile from '../data/monday.json' with { type: 'json' };
import sundayFile from '../data/sunday.json' with { type: 'json' };
import tablesFile from '../data/tables.json' with { type: 'json' };
import thursdayFile from '../data/thursday.json' with { type: 'json' };
import tuesdayFile from '../data/tuesday.json' with { type: 'json' };
import warehouseFile from '../data/warehouses.json' with { type: 'json' };
import wednesdayFile from '../data/wednesday.json' with { type: 'json' };

export type ClaimName = keyof typeof claimsFile;
export interface Claim {
  display: string;
  value: number | string;
  form: string;
  /** What the number says, in words */
  label: string;
  /** The day it belongs to, or "the data" */
  section: string;
  snowflake: string;
  duckdb: string;
}

export const claims = claimsFile as Record<ClaimName, Claim>;
export const value = (name: ClaimName): number => Number(claims[name].value);
export const show = (name: ClaimName): string => claims[name].display;

export const sunday = sundayFile;
export const monday = mondayFile;
export const tuesday = tuesdayFile;
export const wednesday = wednesdayFile;
export const thursday = thursdayFile;
export const map = mapFile;
export const tables = tablesFile;
export const contract = contractFile;
export const definitions = kpiFile;
export const warehouses = warehouseFile;

export interface Call {
  rank: number;
  customer_id: number;
  country: string;
  orders: number;
  last_order: string;
  usual_gap: number;
  silence: number;
  usual_90: number;
  chance: number;
  at_risk: number;
  favourite: string;
  best_hour: number;
  stopped: number;
  sales_next_90: number;
}
