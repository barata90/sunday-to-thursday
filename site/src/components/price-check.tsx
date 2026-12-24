'use client';

import { useMemo, useState } from 'react';
import { addDays, date, int, pct, qar } from '@/lib/format';
import { type Deal, fairPrice, type Kind } from '@/lib/price';
import { useFile } from './use-file';

interface Prices {
  day_zero: string;
  today: number;
  kinds: Kind[];
  districts: Record<string, { arabic: string; municipality: string; deals: Record<string, Deal[]> }>;
}

const NAMES: Record<string, [one: string, many: string]> = { Land: ['plot', 'plots'], House: ['house or villa', 'houses'], Building: ['whole building', 'buildings'] };
const USUAL: Record<string, number> = { Land: 600, House: 450, Building: 700 };

export function PriceCheck() {
  const { data, error } = useFile<Prices>('prices.json');
  const [district, setDistrict] = useState('Al Wukair');
  const [kind, setKind] = useState('Land');
  const [area, setArea] = useState(600);
  const [asked, setAsked] = useState(1_600_000);
  const [loan, setLoan] = useState(1_100_000);

  const names = useMemo(() => (data ? Object.keys(data.districts).sort((a, b) => a.localeCompare(b)) : []), [data]);
  const place = data?.districts[district];
  const kinds = place ? Object.keys(NAMES).filter((k) => place.deals[k]) : [];
  const using = kinds.includes(kind) ? kind : kinds[0];
  const settings = data?.kinds.find((k) => k.kind === using);
  const fair = data && place && using && settings && area > 0 ? fairPrice(place.deals[using]!, settings, area, data.today) : null;

  return (
    <div className="tool">
      <h2>Check a price</h2>
      <p className="soft">Sales registered up to 26 November 2026. Areas are the size of the plot, in square metres.</p>
      <div className="fields">
        <label>
          <span>District</span>
          <select value={district} onChange={(e) => setDistrict(e.target.value)}>
            {(names.length ? names : [district]).map((n) => (
              <option key={n} value={n}>
                {n} {data?.districts[n]?.arabic}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>What is sold</span>
          <select
            value={using ?? kind}
            onChange={(e) => {
              setKind(e.target.value);
              setArea(USUAL[e.target.value]!);
            }}
          >
            {(kinds.length ? kinds : [kind]).map((k) => (
              <option key={k} value={k}>
                {k === 'Land' ? 'Empty land' : k === 'House' ? 'House or villa' : 'Whole building'}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Plot size, m²</span>
          <input type="number" min={80} max={20000} step={10} value={area} onChange={(e) => setArea(+e.target.value)} />
        </label>
        <label>
          <span>Asking price, QAR</span>
          <input type="number" min={0} step={10000} value={asked} onChange={(e) => setAsked(+e.target.value)} />
        </label>
        <label>
          <span>Loan, QAR</span>
          <input type="number" min={0} step={10000} value={loan} onChange={(e) => setLoan(+e.target.value)} />
        </label>
      </div>
      {error && <p role="alert">{error}</p>}
      {fair && using && data && settings && (
        <Verdict fair={fair} using={using} area={area} asked={asked} loan={loan} settings={settings} zero={data.day_zero} />
      )}
    </div>
  );
}

function Verdict({ fair, using, area, asked, loan, settings, zero }: { fair: ReturnType<typeof fairPrice>; using: string; area: number; asked: number; loan: number; settings: Kind; zero: string }) {
  const [low, middle, high] = [fair.low, fair.perM2, fair.high].map((v) => v * area) as [number, number, number];
  const place = asked <= 0 ? null : asked > high ? 'above' : asked < low ? 'below' : 'inside';
  const from = Math.min(low, asked || low) * 0.9;
  const to = Math.max(high, asked) * 1.06;
  const x = (v: number) => (100 * (v - from)) / (to - from);
  return (
    <div className="stack" aria-live="polite">
      <p className="result">
        A {NAMES[using]![0]} like this sells for about {qar(middle)}. Eight of ten go for {qar(low)} to {qar(high)}.
        {place === 'inside' && ' The asking price is inside that range.'}
        {place === 'above' && ` The asking price is ${pct(asked / middle - 1)} above the middle and outside the range. Ask what justifies it.`}
        {place === 'below' && ` The asking price is ${pct(1 - asked / middle)} below the middle and outside the range. Ask what is wrong with it.`}
      </p>
      <div className="ruler" aria-hidden="true">
        <i className="span" style={{ left: `${x(low)}%`, width: `${x(high) - x(low)}%` }} />
        <i className="tick" style={{ left: `${x(middle)}%` }} />
        {asked > 0 && (
          <b style={{ left: `${x(asked)}%` }}>
            <span>asked</span>
          </b>
        )}
      </div>
      {loan > 0 && (
        <p>
          The loan is {pct(loan / middle)} of the middle price and {pct(loan / low)} of the low end. The low end is the careful one to lend on.
        </p>
      )}
      {settings.typical_miss > 0.25 && <p>For whole buildings the typical miss is {pct(settings.typical_miss)}. Use this to prepare a talk with a valuer, not to replace one.</p>}
      <h3>The sales behind it</h3>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Registered</th>
              <th className="r">Plot, m²</th>
              <th className="r">Paid per m²</th>
              <th className="r">For a plot of your size</th>
              <th className="r">Weight</th>
            </tr>
          </thead>
          <tbody>
            {fair.deals.slice(0, 8).map((d, i) => (
              <tr key={i}>
                <td>{date(addDays(zero, d.day))}</td>
                <td className="r">{int(d.area)}</td>
                <td className="r">QAR {int(d.price)}</td>
                <td className="r">QAR {int(d.adjusted)}</td>
                <td className="r">{pct(d.weight, 1)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="soft small">
        The heaviest 8 of {fair.deals.length} sales. New ones and those of a similar size weigh more. The ministry does not publish the age or state of a building, so a visit still matters.
      </p>
    </div>
  );
}
