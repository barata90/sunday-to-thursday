import type { AsyncDuckDB, AsyncDuckDBConnection } from '@duckdb/duckdb-wasm';
import { tables } from './data.ts';

/** A database inside the page. It loads on the first question and only the tables that the question names. */

const WASM_BYTES = 35_913_747;
const listing = tables.tables as Record<string, { file: string; rows: number; bytes: number }>;

interface Session {
  db: AsyncDuckDB;
  con: AsyncDuckDBConnection;
  loaded: Set<string>;
}

let session: Promise<Session> | undefined;

async function start(onProgress: (share: number) => void): Promise<Session> {
  const duckdb = await import('@duckdb/duckdb-wasm');
  const response = await fetch('/duckdb/duckdb-eh.wasm');
  if (!response.ok || !response.body) throw new Error(`The database did not load (HTTP ${response.status}). Reload the page to try again.`);
  const reader = response.body.getReader();
  const chunks: BlobPart[] = [];
  for (let received = 0; ; ) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value as BlobPart);
    received += value.byteLength;
    onProgress(Math.min(0.95, received / WASM_BYTES));
  }
  const db = new duckdb.AsyncDuckDB(new duckdb.VoidLogger(), new Worker('/duckdb/duckdb-browser-eh.worker.js'));
  await db.instantiate(URL.createObjectURL(new Blob(chunks, { type: 'application/wasm' })));
  const con = await db.connect();
  // The site loads nothing from another domain, so the engine may not fetch extensions either. Arrow and CSV it reads by itself.
  await con.query('SET autoinstall_known_extensions = false; SET autoload_known_extensions = false; CREATE SCHEMA clean; CREATE SCHEMA mart');
  return { db, con, loaded: new Set() };
}

export function open(onProgress: (share: number) => void = () => {}): Promise<Session> {
  session ??= start(onProgress).catch((error: unknown) => {
    session = undefined;
    throw error;
  });
  return session;
}

export const tablesIn = (sql: string): string[] => Object.keys(listing).filter((name) => new RegExp(`\\b${name.replace('.', '\\.')}\\b`, 'i').test(sql));

async function unzip(response: Response): Promise<Uint8Array> {
  const packed = await response.arrayBuffer();
  const [first, second] = new Uint8Array(packed, 0, 2);
  if (first !== 0x1f || second !== 0x8b) return new Uint8Array(packed); // the server has unpacked it already
  return new Uint8Array(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}

async function load({ con, loaded }: Session, name: string): Promise<void> {
  if (loaded.has(name)) return;
  const { file } = listing[name]!;
  const response = await fetch(`/data/${file}`);
  if (!response.ok) throw new Error(`${file} did not load (HTTP ${response.status}).`);
  const [schema, table] = name.split('.') as [string, string];
  await con.insertArrowFromIPCStream(await unzip(response), { schema, name: table, create: true });
  loaded.add(name);
}

export interface Answer {
  columns: string[];
  rows: unknown[][];
  milliseconds: number;
}

export async function ask(sql: string, onProgress?: (share: number) => void): Promise<Answer> {
  const s = await open(onProgress);
  for (const name of tablesIn(sql)) await load(s, name);
  onProgress?.(1);
  const started = performance.now();
  const table = await s.con.query(sql);
  const columns = table.schema.fields.map((f) => f.name);
  const rows = table.toArray().map((row) => columns.map((c) => plain(row[c], table.schema.fields.find((f) => f.name === c)?.type.toString() ?? '')));
  return { columns, rows, milliseconds: performance.now() - started };
}

function plain(value: unknown, type: string): unknown {
  if (value === null || value === undefined) return null;
  if (typeof value === 'bigint') return Number(value);
  if (/^Date|^Timestamp/.test(type)) return new Date(Number(value)).toISOString().slice(0, 10);
  if (typeof value === 'object' && value.toString !== Object.prototype.toString) {
    const text = value.toString();
    const scale = /Decimal\[\d+e([+-]?\d+)\]/.exec(type)?.[1];
    return scale && /^-?\d+$/.test(text) ? Number(text) / 10 ** Math.abs(Number(scale)) : Number.isNaN(Number(text)) ? text : Number(text);
  }
  return value;
}

/** Registers a file that the visitor picked. It never leaves the browser. */
export async function own(name: string, text: string, onProgress?: (share: number) => void): Promise<AsyncDuckDBConnection> {
  const s = await open(onProgress);
  await s.db.registerFileText(name, text);
  onProgress?.(1);
  return s.con;
}
