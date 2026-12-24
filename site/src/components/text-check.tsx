'use client';

import { useMemo, useState, type ReactNode } from 'react';
import { checkText } from '@/lib/check-text';
import { claims } from '@/lib/data';

const DRAFT =
  'Good news for Thursday. Land in Qatar is up 9% since 2024, and buyers have spent QAR 190 billion on property since 2020. On the commercial side, 48 of 100 customers on the call list stopped ordering, against 8 of 100 among the biggest. The men’s email brought $770 for every 1,000 shoppers.';

/** Paste a draft, for example one that an assistant wrote, and see which numbers no query supports. */
export function TextCheck() {
  const [text, setText] = useState(DRAFT);
  const found = useMemo(() => checkText(text), [text]);
  const bad = found.filter((f) => f.verdict === 'unknown');
  const good = found.filter((f) => f.verdict === 'published');
  const parts: ReactNode[] = [];
  let at = 0;
  for (const f of found) {
    if (f.verdict === 'skipped') continue;
    parts.push(text.slice(at, f.at));
    parts.push(
      <mark key={f.at} className={f.verdict} data-tip={f.claim ? `${f.verdict === 'published' ? 'Published' : 'The closest published number'}: ${claims[f.claim].display}\n${claims[f.claim].label}` : undefined}>
        {f.text}
      </mark>,
    );
    at = f.at + f.text.length;
  }
  parts.push(text.slice(at));
  return (
    <div className="tool">
      <h2>Check the numbers in a draft</h2>
      <p className="soft">This one contains two that I made up. Change it, or paste your own.</p>
      <label className="after" style={{ marginBottom: '1.2rem' }}>
        <span>Draft</span>
        <textarea rows={5} value={text} onChange={(e) => setText(e.target.value)} />
      </label>
      <p className="checked">{parts}</p>
      <p className="result" aria-live="polite" style={{ marginTop: '1.1rem' }}>
        {found.length === good.length + bad.length && !found.length
          ? 'There is no number in this text.'
          : bad.length
            ? `${bad.length === 1 ? 'One number has' : `${bad.length} numbers have`} no query behind ${bad.length === 1 ? 'it' : 'them'}.`
            : 'Every number that I can check is published.'}
      </p>
      <ul className="findings">
        {bad.map((f) => (
          <li key={f.at}>
            <strong>{f.text}</strong>
            <span>{f.claim ? `The closest published number is ${claims[f.claim].display}. ${claims[f.claim].label}.` : 'No published number says this.'}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
