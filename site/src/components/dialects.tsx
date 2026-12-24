'use client';

import { useState } from 'react';

export interface Engine {
  key: string;
  name: string;
  stands: string;
  same: number;
  asked: number;
  sql: string;
}

/** The same question in the words of five engines. */
export function Engines({ engines }: { engines: Engine[] }) {
  const [at, setAt] = useState(0);
  const e = engines[at]!;
  return (
    <div className="stack">
      <div className="tabs wrap-tabs" role="group" aria-label="Engine">
        {engines.map((x, i) => (
          <button type="button" key={x.key} aria-pressed={i === at} onClick={() => setAt(i)}>
            {x.name}
          </button>
        ))}
      </div>
      <pre className="fixed">
        <code>{e.sql}</code>
      </pre>
      <p>
        <strong>
          {e.same} of {e.asked} answers are the same.
        </strong>{' '}
        {e.stands}
      </p>
    </div>
  );
}

export interface Definition {
  id: string;
  name: string;
  team: string;
  about: string;
  decision: string;
  sql: string;
  dax: string;
  tableau: string;
  lookml: string;
}

const TOOLS = [
  ['sql', 'Snowflake SQL'],
  ['dax', 'Power BI and NusaBI'],
  ['tableau', 'Tableau'],
  ['lookml', 'Looker'],
] as const;

/** One key figure, defined once, in the language of each report tool. */
export function Definitions({ rows, shown }: { rows: Definition[]; shown: Record<string, string> }) {
  const [id, setId] = useState('land_2026_on_2024');
  const [tool, setTool] = useState<(typeof TOOLS)[number][0]>('dax');
  const k = rows.find((r) => r.id === id) ?? rows[0]!;
  const teams = [...new Set(rows.map((r) => r.team))];
  return (
    <div className="stack">
      <div className="fields" style={{ marginBlock: 0 }}>
        <label>
          <span>Key figure</span>
          <select value={k.id} onChange={(e) => setId(e.target.value)}>
            {teams.map((t) => (
              <optgroup key={t} label={t}>
                {rows
                  .filter((r) => r.team === t)
                  .map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name}
                    </option>
                  ))}
              </optgroup>
            ))}
          </select>
        </label>
      </div>
      <p>
        <strong>{shown[k.id]}</strong>. {k.about}
      </p>
      <p>What it decides: {k.decision}</p>
      <div className="tabs wrap-tabs" role="group" aria-label="Report tool">
        {TOOLS.map(([key, label]) => (
          <button type="button" key={key} aria-pressed={tool === key} onClick={() => setTool(key)}>
            {label}
          </button>
        ))}
      </div>
      <pre className="fixed">
        <code>{k[tool]}</code>
      </pre>
    </div>
  );
}
