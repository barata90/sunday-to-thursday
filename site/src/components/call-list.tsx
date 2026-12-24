'use client';

import { useState } from 'react';
import type { Call } from '@/lib/data';
import { date, dec, gbp, int, pct, sentence } from '@/lib/format';
import { useFile } from './use-file';

const hour = (h: number) => (h === 12 ? 'noon' : h > 12 ? `${h - 12} pm` : `${h} am`);

export function CallList({ atStake }: { atStake: number }) {
  const { data, error } = useFile<Record<string, Call[]>>('calls.json');
  const [sunday, setSunday] = useState('2011-01-30');
  const [calls, setCalls] = useState(10);
  const [shown, setShown] = useState(false);
  const [cost, setCost] = useState(10);
  const [margin, setMargin] = useState(30);

  const sundays = data ? Object.keys(data) : [sunday];
  const at = sundays.indexOf(sunday);
  const list = (data?.[sunday] ?? []).slice(0, calls);
  const gone = list.filter((c) => c.stopped);
  const pick = (next: string) => {
    setSunday(next);
    setShown(false);
  };
  const needed = cost / (atStake * (margin / 100));

  return (
    <div className="tool">
      <h2>Pick a Sunday</h2>
      <p className="soft">The list uses only what was known that morning. Customers are numbers, as in the original file.</p>
      <div className="fields">
        <label>
          <span>Sunday</span>
          <select value={sunday} onChange={(e) => pick(e.target.value)}>
            {sundays.map((s) => (
              <option key={s} value={s}>
                {date(s)}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>
            Calls we can make this week: <output>{calls}</output>
          </span>
          <input type="range" min={5} max={50} step={5} value={calls} onChange={(e) => setCalls(+e.target.value)} />
        </label>
        <div className="buttons">
          <button type="button" className="button" disabled={at <= 0} onClick={() => pick(sundays[at - 1]!)}>
            Earlier
          </button>
          <button type="button" className="button" disabled={at < 0 || at >= sundays.length - 1} onClick={() => pick(sundays[at + 1]!)}>
            Later
          </button>
        </div>
      </div>
      {error && <p role="alert">{error}</p>}
      <div className="scroll">
        <table className="calls">
          <thead>
            <tr>
              <th>Customer</th>
              <th className="r">Orders every</th>
              <th className="r">Silent for</th>
              <th className="r">Usual sales in 90 days</th>
              <th className="r">Chance to stop</th>
              <th>Start with</th>
              <th>Orders around</th>
              {shown && <th className="r">In the next 90 days</th>}
            </tr>
          </thead>
          <tbody>
            {list.map((c) => (
              <tr key={c.customer_id}>
                <td>
                  {c.customer_id}
                  {c.country !== 'United Kingdom' && <span className="soft"> in {c.country === 'EIRE' ? 'Ireland' : c.country}</span>}
                </td>
                <td className="r">{dec(c.usual_gap, 0)} days</td>
                <td className="r">{int(c.silence)} days</td>
                <td className="r">{gbp(c.usual_90)}</td>
                <td className="r">{pct(c.chance)}</td>
                <td>{sentence(c.favourite)}</td>
                <td>{hour(c.best_hour)}</td>
                {shown && <td className="r">{c.stopped ? <strong className="gone">ordered nothing</strong> : gbp(c.sales_next_90)}</td>}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="after">
        {shown ? (
          <p className="result" aria-live="polite">
            {gone.length} of these {list.length} ordered nothing in the next 90 days. In a usual 90 days they spend {gbp(gone.reduce((s, c) => s + c.usual_90, 0))} together.
          </p>
        ) : (
          <button type="button" className="button solid" disabled={!data} onClick={() => setShown(true)}>
            Show what happened next
          </button>
        )}
      </div>
      <h3>Does the call pay?</h3>
      <div className="fields">
        <label>
          <span>One call costs, in pounds</span>
          <input type="number" min={0} value={cost} onChange={(e) => setCost(Math.max(0, +e.target.value))} />
        </label>
        <label>
          <span>
            Kept from every £100 of sales: <output>£{margin}</output>
          </span>
          <input type="range" min={5} max={60} step={5} value={margin} onChange={(e) => setMargin(+e.target.value)} />
        </label>
      </div>
      <p className="result" aria-live="polite">
        The calls pay for themselves when they bring back {needed >= 1 ? 'more customers than the list can reach' : needed < 0.01 ? 'fewer than 1 of every 100 customers who would have left' : `${Math.ceil(100 * needed)} of every 100 customers who would have left`}.
      </p>
    </div>
  );
}
