'use client';

import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { claims, type Claim, type ClaimName } from '@/lib/data';
import type { Answer } from '@/lib/db';

const Open = createContext<(name: ClaimName) => void>(() => {});

/** A published number. Press it to see the query behind it. */
export function N({ id, of = '' }: { id: ClaimName; of?: string }) {
  const open = useContext(Open);
  return (
    <button type="button" className="n" onClick={() => open(id)} title="Show the query behind this number">
      {claims[id].display}
      {of}
    </button>
  );
}

export function Proofs({ children }: { children: ReactNode }) {
  const [name, setName] = useState<ClaimName | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const open = useCallback((next: ClaimName) => {
    setName(next);
    dialog.current?.showModal();
  }, []);
  return (
    <Open.Provider value={open}>
      {children}
      <dialog className="proof" ref={dialog} aria-label="The query behind a number" onClick={(e) => e.target === dialog.current && dialog.current?.close()} onClose={() => setName(null)}>
        {name && <Drawer key={name} claim={claims[name]} close={() => dialog.current?.close()} />}
      </dialog>
    </Open.Provider>
  );
}

function same(answer: Answer, claim: Claim): boolean {
  const got = answer.rows[0]?.[0];
  return typeof claim.value === 'string' ? got === claim.value : Math.abs(Number(got) - claim.value) <= 1e-6 * Math.max(1, Math.abs(claim.value));
}

function Drawer({ claim, close }: { claim: Claim; close: () => void }) {
  const [dialect, setDialect] = useState<'snowflake' | 'duckdb'>('snowflake');
  const runner = useQuery(claim.duckdb);
  const untouched = runner.sql === claim.duckdb;
  return (
    <div className="inside stack">
      <div className="buttons" style={{ justifyContent: 'space-between', alignItems: 'center' }}>
        <p className="soft">This number is the answer to one query.</p>
        <button type="button" className="button" onClick={close} autoFocus>
          Close
        </button>
      </div>
      <p className="big">{claim.display}</p>
      <div className="tabs" role="group" aria-label="Dialect">
        <button type="button" aria-pressed={dialect === 'snowflake'} onClick={() => setDialect('snowflake')}>
          As written for Snowflake
        </button>
        <button type="button" aria-pressed={dialect === 'duckdb'} onClick={() => setDialect('duckdb')}>
          For your browser
        </button>
      </div>
      {dialect === 'snowflake' ? (
        <pre>
          <code>{claim.snowflake}</code>
        </pre>
      ) : (
        <label>
          <span>Change it if you like. It runs on the same tables.</span>
          <textarea className="sql" value={runner.sql} onChange={(e) => runner.setSql(e.target.value)} spellCheck={false} rows={Math.min(20, runner.sql.split('\n').length + 1)} />
        </label>
      )}
      <button type="button" className="button solid" onClick={runner.run} disabled={runner.busy}>
        {runner.busy ? 'Working' : 'Run it in my browser'}
      </button>
      <RunState runner={runner} />
      {runner.answer && untouched && <p>{same(runner.answer, claim) ? 'Your browser worked out the same number from the same rows.' : 'Your browser got a different number. Please tell me, that should not happen.'}</p>}
      <p className="soft small">The first run downloads a small database (about 8 MB). After that a query takes a moment. The tables hold the published open data, nothing personal.</p>
    </div>
  );
}

export interface Runner {
  sql: string;
  setSql: (sql: string) => void;
  run: () => void;
  busy: boolean;
  share: number;
  answer: Answer | null;
  error: string | null;
}

export function useQuery(initial: string): Runner {
  const [sql, setSql] = useState(initial);
  const [state, setState] = useState<{ busy: boolean; share: number; answer: Answer | null; error: string | null }>({ busy: false, share: 0, answer: null, error: null });
  const alive = useRef(true);
  useEffect(() => {
    alive.current = true;
    return () => {
      alive.current = false;
    };
  }, []);
  const run = () => {
    setState({ busy: true, share: 0.02, answer: null, error: null });
    void (async () => {
      try {
        const { ask } = await import('@/lib/db');
        const answer = await ask(sql, (share) => alive.current && setState((s) => ({ ...s, share })));
        if (alive.current) setState({ busy: false, share: 1, answer, error: null });
      } catch (error) {
        if (alive.current) setState({ busy: false, share: 0, answer: null, error: error instanceof Error ? error.message : String(error) });
      }
    })();
  };
  return { sql, setSql, run, ...state };
}

export function RunState({ runner }: { runner: Runner }) {
  if (runner.error)
    return (
      <p role="alert">
        <strong>The query did not run.</strong> {runner.error}
      </p>
    );
  if (runner.busy)
    return (
      <div className="meter" role="progressbar" aria-label="Loading the database" aria-valuenow={Math.round(100 * runner.share)}>
        <i style={{ width: `${100 * runner.share}%` }} />
      </div>
    );
  if (!runner.answer) return null;
  const { columns, rows, milliseconds } = runner.answer;
  return (
    <div className="scroll" aria-live="polite">
      <table>
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c}>{c.length > 40 ? 'answer' : c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 50).map((row, i) => (
            <tr key={i}>
              {row.map((cell, j) => (
                <td key={j}>{cell === null ? 'empty' : typeof cell === 'number' ? cell.toLocaleString('en-GB', { maximumFractionDigits: 6 }) : String(cell)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="soft small" style={{ marginTop: '0.5rem' }}>
        {rows.length > 50 ? `First 50 of ${rows.length.toLocaleString('en-GB')} rows. ` : ''}
        {milliseconds < 1 ? 'Under a millisecond' : `${Math.round(milliseconds)} milliseconds`} on your own computer.
      </p>
    </div>
  );
}
