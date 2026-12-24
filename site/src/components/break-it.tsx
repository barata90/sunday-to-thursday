'use client';

import { useState } from 'react';

export interface Finding {
  rule: string;
  level: string;
  message: string;
}

export interface Try {
  fault: string;
  may_build: boolean;
  findings: Finding[];
}

/** The steps of the state machine, with the names they have in the template. */
const STEPS: Array<[name: string, service: string, what: string]> = [
  ['Fetch the files', 'Lambda, S3', 'Download both Qatari files and keep every version'],
  ['Is anything new?', 'Step Functions', 'If both are the same as last week, the run ends here'],
  ['Check the contract', 'Lambda', 'Nine rules that a new file has to pass'],
  ['May we build on it?', 'Step Functions', 'A broken rule of the strict kind ends the run'],
  ['Work out the week', 'Lambda, Snowflake', 'Load, clean, model, and answer the 92 queries'],
  ['Publish and tell', 'S3, SNS', 'Swap in the new numbers and write which ones changed'],
];

export function BreakIt({ tries }: { tries: Try[] }) {
  const [at, setAt] = useState(() => tries.findIndex((t) => t.fault.includes('square feet')));
  const chosen = tries[at]!;
  const reached = chosen.may_build ? STEPS.length : 4;
  return (
    <div className="tool">
      <h2>Break the file yourself</h2>
      <p className="soft">Each fault below was put into a copy of the ministry’s real file, and the real check was run on it. Choose one and see how far the run gets.</p>
      <div className="choices" role="radiogroup" aria-label="What goes wrong">
        {tries.map((t, i) => (
          <label key={t.fault}>
            <input type="radio" name="fault" checked={i === at} onChange={() => setAt(i)} />
            <span>{t.fault}</span>
          </label>
        ))}
      </div>
      <ol className="track">
        {STEPS.map(([name, service, what], i) => {
          const last = !chosen.may_build && i === 3;
          return (
            <li key={name} className={i < reached ? (last ? 'end' : 'done') : 'off'}>
              <i aria-hidden="true" className={name.endsWith('?') ? 'ask' : undefined} />
              <strong>{name}</strong>
              <span className="service">{service}</span>
              <span className="what">{what}</span>
              <span className="hide">{i < reached ? (last ? 'The run stops here.' : 'Done.') : 'Not reached.'}</span>
            </li>
          );
        })}
      </ol>
      <div className="mail" aria-live="polite">
        <p className="result">{chosen.may_build ? (chosen.findings.length ? 'The run goes on, and the message says what to look at.' : 'The run goes on.') : 'The run stops. Nothing is published, and last week’s numbers stay up.'}</p>
        <ul>
          {chosen.findings.map((f) => (
            <li key={f.rule} className={f.level}>
              <strong>{f.level === 'stop' ? 'Stop' : 'Please look'}</strong>
              <span>{f.message}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
