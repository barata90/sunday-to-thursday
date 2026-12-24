'use client';

import { useState } from 'react';
import { dec, int, pct } from '@/lib/format';
import { peopleNeeded, read } from '@/lib/test';

const perThousand = (v: number) => dec(Math.abs(1000 * v), Math.abs(1000 * v) < 10 ? 1 : 0);

export function ReadTest({ a, b }: { a: { people: number; buyers: number }; b: { people: number; buyers: number } }) {
  const [form, setForm] = useState({ ap: a.people, ab: a.buyers, bp: b.people, bb: b.buyers });
  const field = (key: keyof typeof form, label: string) => (
    <label>
      <span>{label}</span>
      <input type="number" min={0} value={form[key]} onChange={(e) => setForm({ ...form, [key]: Math.max(0, Math.round(+e.target.value)) })} />
    </label>
  );
  const valid = form.ap > 0 && form.bp > 0 && form.ab <= form.ap && form.bb <= form.bp;
  const r = valid ? read({ people: form.ap, buyers: form.ab }, { people: form.bp, buyers: form.bb }) : null;
  return (
    <div className="tool">
      <h2>Read a test</h2>
      <p className="soft">It starts with the real test: no email against the men&rsquo;s email. Type over it with your own.</p>
      <div className="fields">
        {field('ap', 'People in group A')}
        {field('ab', 'Bought in group A')}
        {field('bp', 'People in group B')}
        {field('bb', 'Bought in group B')}
      </div>
      <div aria-live="polite" className="stack">
        {!r && <p className="result">A group cannot have more buyers than people.</p>}
        {r && r.splitP < 0.001 && <p className="result">Stop. The two groups should be the same size and they are not. Something went wrong in the draw, so do not trust the result.</p>}
        {r && r.splitP >= 0.001 && (
          <>
            <p className="result">
              {r.low > 0
                ? `B is better. Of every 1,000 people, ${perThousand(r.low)} to ${perThousand(r.high)} more buy.`
                : r.high < 0
                  ? `B is worse. Of every 1,000 people, ${perThousand(r.high)} to ${perThousand(r.low)} fewer buy.`
                  : `This test cannot tell. The real change may be anything from ${perThousand(r.low)} fewer to ${perThousand(r.high)} more buyers per 1,000 people.`}
            </p>
            <p className="soft">
              {pct(r.rateA, 2)} against {pct(r.rateB, 2)}. If the two were really the same, a gap this wide would turn up in {r.p < 0.0001 ? 'fewer than 1 of 10,000' : r.p < 0.01 ? `${dec(1000 * r.p, 1)} of 1,000` : `${dec(100 * r.p, 0)} of 100`} tests.
            </p>
          </>
        )}
      </div>
    </div>
  );
}

export function PlanTest() {
  const [rate, setRate] = useState(3);
  const [change, setChange] = useState(0.5);
  const [week, setWeek] = useState(8000);
  const need = peopleNeeded(rate / 100, change / 100);
  const weeks = Math.ceil((2 * need) / week);
  return (
    <div className="tool">
      <h2>Plan the next one</h2>
      <p className="soft">Do this before the test starts. It tells you when you are allowed to look.</p>
      <div className="fields">
        <label>
          <span>Buy today, of every 100</span>
          <input type="number" min={0.1} max={99} step={0.1} value={rate} onChange={(e) => setRate(+e.target.value)} />
        </label>
        <label>
          <span>Smallest change worth acting on, in points</span>
          <input type="number" min={0.05} step={0.05} value={change} onChange={(e) => setChange(+e.target.value)} />
        </label>
        <label>
          <span>People we reach in a week</span>
          <input type="number" min={1} value={week} onChange={(e) => setWeek(Math.max(1, +e.target.value))} />
        </label>
      </div>
      <p className="result" aria-live="polite">
        {Number.isFinite(need) ? `${int(need)} people in each group, so ${weeks === 1 ? 'one week' : `${int(weeks)} weeks`}. Look once, at the end.` : 'With these numbers there is nothing to test. Check the rate and the change.'}
      </p>
      <p className="soft">At this size the test finds a real change of that size four times out of five, and raises a false alarm once in twenty.</p>
    </div>
  );
}
