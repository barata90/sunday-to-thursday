'use client';

import type { AsyncDuckDBConnection } from '@duckdb/duckdb-wasm';
import { useState } from 'react';
import { dec, int, pct } from '@/lib/format';
import { asAmount, asDate, type Late, lateList, rows, type Weight } from '@/lib/orders';

const guess = (columns: string[], words: RegExp) => columns.find((c) => words.test(c)) ?? columns[0] ?? '';

export function OwnOrders({ weights, season, sampleDay }: { weights: Weight[]; season: number; sampleDay: string }) {
  const [con, setCon] = useState<AsyncDuckDBConnection | null>(null);
  const [file, setFile] = useState('');
  const [columns, setColumns] = useState<string[]>([]);
  const [map, setMap] = useState({ customer: '', day: '', amount: '' });
  const [share, setShare] = useState(0);
  const [list, setList] = useState<Late[] | null>(null);
  const [note, setNote] = useState('');
  const [error, setError] = useState('');

  const attempt = async (work: () => Promise<void>) => {
    setError('');
    setNote('');
    setList(null);
    setShare(0.02);
    try {
      await work();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
    setShare(0);
  };

  const pick = (chosen: File) =>
    attempt(async () => {
      const { own } = await import('@/lib/db');
      const connection = await own('orders.csv', await chosen.text(), setShare);
      const found = await rows<{ column_name: string }>(connection, "DESCRIBE SELECT * FROM read_csv('orders.csv', header = true, sample_size = -1, ignore_errors = true)");
      const names = found.map((r) => r.column_name);
      if (names.length < 3) throw new Error('The file needs at least three columns: a customer, a date and an amount.');
      setCon(connection);
      setFile(chosen.name);
      setColumns(names);
      setMap({ customer: guess(names, /customer|client|account|pelanggan|buyer/i), day: guess(names, /date|day|tanggal|time/i), amount: guess(names, /amount|sales|total|revenue|value|price|jumlah/i) });
    });

  const own = () =>
    attempt(async () => {
      if (!con) return;
      const source = `SELECT "${map.customer.replaceAll('"', '""')}" AS customer, ${asDate(map.day)} AS day, ${asAmount(map.amount)} AS amount FROM read_csv('orders.csv', header = true, sample_size = -1, ignore_errors = true)`;
      const [facts] = await rows<{ lines: number; used: number; customers: number; last: string }>(
        con,
        `SELECT COUNT(*) AS lines, COUNT(*) FILTER (WHERE customer IS NOT NULL AND day IS NOT NULL AND amount IS NOT NULL) AS used, COUNT(DISTINCT customer) AS customers, CAST(MAX(day) AS VARCHAR) AS last FROM (${source})`,
      );
      if (!facts?.used) throw new Error('No line has a customer, a date and an amount that can be read. Check the three columns.');
      const found = await rows<Late>(con, lateList(`SELECT * FROM (${source}) WHERE customer IS NOT NULL AND day IS NOT NULL AND amount IS NOT NULL`, weights, season));
      setList(found);
      setNote(
        `${int(facts.used)} of ${int(facts.lines)} lines used, ${int(facts.customers)} customers, last order on ${facts.last}.${found.length ? '' : ' Nobody is late, or no customer has the four order days in the last year that the list needs to know a rhythm.'}`,
      );
    });

  const sample = () =>
    attempt(async () => {
      const { ask, open } = await import('@/lib/db');
      await ask('SELECT COUNT(*) FROM clean.customer_days', setShare);
      const { con: connection } = await open();
      setList(await rows<Late>(connection, lateList('SELECT customer_id AS customer, day, net_sales AS amount FROM clean.customer_days', weights, season, sampleDay)));
      setNote('This is the wholesaler’s file, worked out just now on your computer. It is the same list as above for the last Sunday.');
    });

  return (
    <div className="tool">
      <h2>Now with your own orders</h2>
      <p>Choose a CSV file with a customer, a date and an amount on every line. It is read inside this page and never leaves your computer.</p>
      <div className="fields">
        <label>
          <span>Your file</span>
          <input type="file" accept=".csv,.txt,text/csv" onChange={(e) => e.target.files?.[0] && void pick(e.target.files[0])} />
        </label>
        <div>
          <button type="button" className="button" onClick={() => void sample()} disabled={share > 0}>
            Try it with the wholesaler&rsquo;s file
          </button>
        </div>
      </div>
      {columns.length > 0 && (
        <>
          <p>
            <strong>{file}</strong> has {columns.length} columns. Which ones are these?
          </p>
          <div className="fields">
            {(
              [
                ['customer', 'The customer'],
                ['day', 'The date'],
                ['amount', 'The amount'],
              ] as const
            ).map(([key, label]) => (
              <label key={key}>
                <span>{label}</span>
                <select value={map[key]} onChange={(e) => setMap({ ...map, [key]: e.target.value })}>
                  {columns.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </label>
            ))}
            <div>
              <button type="button" className="button solid" onClick={() => void own()} disabled={share > 0}>
                Make my list
              </button>
            </div>
          </div>
        </>
      )}
      {share > 0 && (
        <div className="meter" role="progressbar" aria-label="Loading the database" aria-valuenow={Math.round(100 * share)}>
          <i style={{ width: `${100 * share}%` }} />
        </div>
      )}
      {error && <p role="alert">{error}</p>}
      {note && <p className="note-line">{note}</p>}
      {list && list.length > 0 && (
        <div className="scroll" style={{ maxHeight: '26rem', overflowY: 'auto' }}>
          <table>
            <thead>
              <tr>
                <th>Customer</th>
                <th className="r">Orders in a year</th>
                <th className="r">Orders every</th>
                <th className="r">Silent for</th>
                <th className="r">Usual sales in 90 days</th>
                <th className="r">Chance to stop</th>
              </tr>
            </thead>
            <tbody>
              {list.map((c) => (
                <tr key={c.customer}>
                  <td>{c.customer}</td>
                  <td className="r">{c.orders}</td>
                  <td className="r">{dec(c.usual_gap, 0)} days</td>
                  <td className="r">{c.silence} days</td>
                  <td className="r">{int(c.usual_90)}</td>
                  <td className="r">{pct(c.chance)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="soft small">The chance was learned from the wholesaler&rsquo;s customers. On your own file, read it as an order of priority until the model has been fitted to a few months of your data.</p>
    </div>
  );
}
