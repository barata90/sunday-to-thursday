'use client';

import { useState } from 'react';
import { claims, type ClaimName } from '@/lib/data';
import { N } from './proof';

type Mark = 'same' | 'different';
const names = Object.keys(claims) as ClaimName[];
const sections = [...new Set(names.map((n) => claims[n].section))];

/** All numbers in one table. One button lets the visitor's own browser work out every one of them. */
export function RunAll() {
  const [marks, setMarks] = useState<Partial<Record<ClaimName, Mark>>>({});
  const [state, setState] = useState<'idle' | 'loading' | 'running' | 'done' | 'failed'>('idle');
  const [note, setNote] = useState('');
  const [share, setShare] = useState(0);

  const run = async () => {
    setMarks({});
    setNote('');
    setShare(0);
    setState('loading');
    try {
      const { ask } = await import('@/lib/db');
      let milliseconds = 0;
      const seen: Partial<Record<ClaimName, Mark>> = {};
      for (const [i, name] of names.entries()) {
        const { duckdb, value } = claims[name];
        const answer = await ask(duckdb, i ? undefined : (s) => setShare(s * 0.6));
        const got = answer.rows[0]?.[0];
        milliseconds += answer.milliseconds;
        seen[name] = (typeof value === 'string' ? got === value : Math.abs(Number(got) - value) <= 1e-6 * Math.max(1, Math.abs(value))) ? 'same' : 'different';
        if (!i) setState('running');
        setMarks({ ...seen });
        setShare(0.6 + (0.4 * (i + 1)) / names.length);
      }
      const wrong = names.filter((n) => seen[n] !== 'same').length;
      setNote(wrong ? `${wrong} of ${names.length} are different. Please tell me, that should not happen.` : `All ${names.length} are the same. The queries took ${(milliseconds / 1000).toFixed(1)} seconds on your computer.`);
      setState('done');
    } catch (error) {
      setNote(error instanceof Error ? error.message : String(error));
      setState('failed');
    }
  };

  const busy = state === 'loading' || state === 'running';
  return (
    <>
      <div className="tool">
        <h2>Work them all out again</h2>
        <p>Your browser downloads a small database and the finished tables, about 11 MB, and runs every query below. Nothing is sent anywhere.</p>
        <div className="buttons" style={{ marginTop: '1.2rem' }}>
          <button type="button" className="button solid" onClick={() => void run()} disabled={busy}>
            {busy ? 'Working' : state === 'idle' ? `Run all ${names.length}` : 'Run them again'}
          </button>
        </div>
        {busy && (
          <div className="meter" style={{ marginTop: '1.2rem' }} role="progressbar" aria-label="Progress" aria-valuenow={Math.round(100 * share)}>
            <i style={{ width: `${100 * share}%` }} />
          </div>
        )}
        <p className="result" aria-live="polite" id="run-result" style={{ marginTop: note ? '1.1rem' : 0 }}>
          {note}
        </p>
      </div>
      {sections.map((section) => (
        <section key={section} className="block">
          <h2>{section === 'the data' ? 'The data' : section}</h2>
          <table className="numbers">
            <tbody>
              {names
                .filter((n) => claims[n].section === section)
                .map((n) => (
                  <tr key={n} id={n}>
                    <td>{claims[n].label}</td>
                    <td className="r">
                      <N id={n} />
                    </td>
                    <td className={marks[n]}>{marks[n] === 'same' ? 'same' : marks[n] ? 'different' : ''}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </section>
      ))}
    </>
  );
}
