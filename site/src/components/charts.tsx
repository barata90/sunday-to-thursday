import type { ReactNode } from 'react';
import { map } from '@/lib/data';
import { date, dec, int, pct, qar } from '@/lib/format';

/* Charts are drawn on the server as plain SVG. A mark with data-tip explains itself under the pointer, and every chart has its
   numbers in a table right below it. */

export function Figure({ says, note, children, table }: { says: ReactNode; note?: ReactNode; children: ReactNode; table?: { head: string[]; rows: Array<Array<string | number>> } }) {
  return (
    <figure className="chart">
      <figcaption>{says}</figcaption>
      {children}
      {note && <p className="note">{note}</p>}
      {table && (
        <details>
          <summary>Show the numbers</summary>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  {table.head.map((h, i) => (
                    <th key={h} className={i ? 'r' : undefined}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {table.rows.map((row, i) => (
                  <tr key={i}>
                    {row.map((cell, j) => (
                      <td key={j} className={j ? 'r' : undefined}>
                        {cell}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}
    </figure>
  );
}

export function Hundred({ on, children }: { on: number; children: ReactNode }) {
  return (
    <div className="hundred">
      <div className="dots" role="img" aria-label={`${on} of 100`}>
        {Array.from({ length: 100 }, (_, i) => (
          <i key={i} className={i < on ? 'on' : undefined} />
        ))}
      </div>
      <p>
        <strong>{on} of 100</strong> {children}
      </p>
    </div>
  );
}

export interface Bar {
  label: string;
  value: number;
  shown: string;
  look?: 'ours' | 'bound';
  tip?: string;
}

export function Bars({ rows, tight = false }: { rows: Bar[]; tight?: boolean }) {
  const most = Math.max(...rows.map((r) => r.value));
  return (
    <ul className={tight ? 'bars tight' : 'bars'}>
      {rows.map((r) => (
        <li key={r.label} className={r.look} data-tip={r.tip}>
          <span>{r.label}</span>
          <span className="track">
            <span className="fill" style={{ width: `${(78 * r.value) / most}%` }} />
            <span className="val">{r.shown}</span>
          </span>
        </li>
      ))}
    </ul>
  );
}

export interface SeasonWeek {
  week: string;
  load: number;
  error: number;
  first_day: string;
  last_day: string;
}

const during = (week: string) => (week.startsWith('Ramadan') ? 'mark' : week.includes('after Eid') ? 'mark gulf' : 'mark other');

/** Fifteen weeks around Ramadan. The line is a normal day. */
export function Season({ weeks, compact = false }: { weeks: SeasonWeek[]; compact?: boolean }) {
  const w = compact ? 300 : 1040;
  const h = compact ? 132 : 390;
  const pad = compact ? { l: 0, r: 0, t: 8, b: 22 } : { l: 44, r: 6, t: 26, b: 74 };
  const top = 1.2;
  const highest = Math.max(...weeks.map((k) => k.load));
  const y = (v: number) => pad.t + (1 - v / top) * (h - pad.t - pad.b);
  const step = (w - pad.l - pad.r) / weeks.length;
  const bar = step - (compact ? 3 : 10);
  return (
    <svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`Visitors per open day around Ramadan 2027, as a share of a normal day: ${weeks.map((k) => `${k.week} ${pct(k.load)}`).join(', ')}`}>
      {!compact &&
        [0, 0.5, 1].map((v) => (
          <g key={v}>
            <line className="grid-line" x1={pad.l} x2={w} y1={y(v)} y2={y(v)} />
            <text className="axis" x={pad.l - 8} y={y(v) + 4} textAnchor="end">
              {pct(v)}
            </text>
          </g>
        ))}
      {weeks.map((k, i) => {
        const x = pad.l + i * step + (step - bar) / 2;
        const eid = k.week === 'the week of Eid';
        return (
          <g key={k.week} data-tip={`${k.week}, ${date(k.first_day, 'short')} to ${date(k.last_day, 'short')}\n${pct(k.load)} of a normal day${eid ? ' on the days that are open' : `, give or take ${dec(196 * k.error, 0)} points`}`}>
            <rect x={x - 3} y={pad.t} width={bar + 6} height={h - pad.t - pad.b} fill="transparent" />
            <path className={during(k.week)} opacity={eid ? 0.45 : 1} d={`M${x} ${y(0)}V${y(k.load) + 3}q0 -3 3 -3h${bar - 6}q3 0 3 3V${y(0)}Z`} />
            {!compact && (
              <>
                <text x={x + bar / 2} y={y(k.load) + (k.load > 1 ? -8 : 21)} textAnchor="middle" fontSize="15" fontWeight="600" fill={k.load > 1 || during(k.week).endsWith('other') || eid ? '#000' : '#fff'}>
                  {pct(k.load)}
                </text>
                <text className="axis" x={x + bar / 2} y={h - pad.b + 20} textAnchor="middle">
                  {date(k.first_day, 'short')}
                </text>
              </>
            )}
          </g>
        );
      })}
      <line x1={pad.l} x2={w} y1={y(1)} y2={y(1)} stroke="#000" strokeWidth={compact ? 1 : 1.5} strokeDasharray={compact ? '3 3' : undefined} />
      {compact ? (
        <>
          {weeks.map((k, i) =>
            k.week === 'Ramadan week 1' || k.load === highest ? (
              <text key={k.week} x={pad.l + (i + 0.5) * step} y={y(k.load) - 4} textAnchor="middle" fontSize="12.5" fontWeight="600" stroke="#fff" strokeWidth="4" paintOrder="stroke">
                {pct(k.load)}
              </text>
            ) : null,
          )}
          <text className="axis" x={step * 4} y={h - 5} fontSize="12">
            Ramadan
          </text>
          <text className="axis" x={w} y={h - 5} textAnchor="end" fontSize="12">
            after Eid
          </text>
        </>
      ) : (
        (
          [
            [0, 4, 'before'],
            [4, 8, 'Ramadan'],
            [8, 9, 'Eid'],
            [9, 15, 'after Eid'],
          ] as const
        ).map(([a, b, name]) => (
          <g key={name}>
            <line x1={pad.l + a * step + 6} x2={pad.l + b * step - 6} y1={h - pad.b + 36} y2={h - pad.b + 36} stroke="#000" />
            <text x={pad.l + ((a + b) / 2) * step} y={h - pad.b + 58} textAnchor="middle" fontSize="15" fontWeight="500">
              {name}
            </text>
          </g>
        ))
      )}
    </svg>
  );
}

/** Twelve months of a promise: the dot is what happened, the band is where a true 80% falls by chance. */
export function Promised({ months, promise }: { months: Array<{ month: string; deals: number; inside: number; low: number; high: number }>; promise: number }) {
  const w = 1040;
  const h = 300;
  const pad = { l: 48, r: 130, t: 16, b: 40 };
  const step = (w - pad.l - pad.r) / months.length;
  const x = (i: number) => pad.l + (i + 0.5) * step;
  const y = (v: number) => pad.t + ((1 - v) / 0.4) * (h - pad.t - pad.b);
  return (
    <svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`Share of sales inside the range, month by month: ${months.map((m) => `${date(m.month, 'month')} ${pct(m.inside)}`).join(', ')}`}>
      {[0.6, 0.7, 0.8, 0.9, 1].map((v) => (
        <g key={v}>
          <line className="grid-line" x1={pad.l} x2={w - pad.r} y1={y(v)} y2={y(v)} />
          <text className="axis" x={pad.l - 8} y={y(v) + 4} textAnchor="end">
            {pct(v)}
          </text>
        </g>
      ))}
      {months.map((m, i) => (
        <g key={m.month} data-tip={`${date(m.month, 'month')}\n${pct(m.inside)} of ${int(m.deals)} sales inside the range\nBy chance alone ${pct(m.low)} to ${pct(m.high)}`}>
          <rect x={x(i) - step / 2} y={pad.t} width={step} height={h - pad.t - pad.b} fill="transparent" />
          <rect x={x(i) - step / 2 + 5} y={y(m.high)} width={step - 10} height={y(m.low) - y(m.high)} fill="#e4e7e7" />
          <circle cx={x(i)} cy={y(m.inside)} r="8" className="mark" stroke="#fff" strokeWidth="2" />
          <text className="axis" x={x(i)} y={h - 14} textAnchor="middle">
            {date(m.month, 'month').slice(0, 3)}
          </text>
        </g>
      ))}
      <line x1={pad.l} x2={w - pad.r} y1={y(promise)} y2={y(promise)} stroke="#000" strokeWidth="1.5" />
      <text x={w - pad.r + 10} y={y(promise) + 5} fontSize="15" fontWeight="500">
        promised
      </text>
    </svg>
  );
}

export interface Quarter {
  quarter: string;
  index: number;
  low: number;
  high: number;
  average_price: number;
  plots: number;
}

const quarterName = (iso: string) => `${['January to March', 'April to June', 'July to September', 'October to December'][(Number(iso.slice(5, 7)) - 1) / 3]} ${iso.slice(0, 4)}`;

/** The like for like index with its range, next to what the plain average would say. */
export function LandIndex({ index, compact = false }: { index: Quarter[]; compact?: boolean }) {
  const w = compact ? 300 : 1040;
  const h = compact ? 132 : 400;
  const pad = compact ? { l: 0, r: 34, t: 10, b: 20 } : { l: 44, r: 150, t: 20, b: 36 };
  const base = index.filter((q) => q.quarter.startsWith('2024')).reduce((s, q) => s + q.average_price, 0) / 4;
  const plain = index.map((q) => (100 * q.average_price) / base);
  const min = 90;
  const max = 130;
  const x = (i: number) => pad.l + (i * (w - pad.l - pad.r)) / (index.length - 1);
  const y = (v: number) => pad.t + ((max - v) / (max - min)) * (h - pad.t - pad.b);
  const line = (values: number[]) => values.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join('');
  const band = `${line(index.map((q) => q.high))}${index
    .map((q, i) => `L${x(i).toFixed(1)} ${y(q.low).toFixed(1)}`)
    .reverse()
    .join('')}Z`;
  const last = index.length - 1;
  return (
    <svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`Price of land, 2024 is 100. Like for like it ends at ${dec(index[last]!.index)}. The plain average swings between ${dec(Math.min(...plain), 0)} and ${dec(Math.max(...plain), 0)}.`}>
      {!compact &&
        [90, 100, 110, 120, 130].map((v) => (
          <g key={v}>
            <line className="grid-line" x1={pad.l} x2={w - pad.r} y1={y(v)} y2={y(v)} />
            <text className="axis" x={pad.l - 8} y={y(v) + 4} textAnchor="end">
              {v}
            </text>
          </g>
        ))}
      {index.map((q, i) =>
        q.quarter.endsWith('01-01') && (!compact || Number(q.quarter.slice(0, 4)) % 2 === 0) ? (
          <text key={q.quarter} className="axis" x={x(i)} y={h - (compact ? 4 : 10)} textAnchor={compact && i > last - 3 ? 'end' : 'middle'} fontSize={compact ? 12 : 13}>
            {q.quarter.slice(0, 4)}
          </text>
        ) : null,
      )}
      {compact && (
        <>
          <line className="grid-line" x1={0} x2={w - pad.r} y1={y(100)} y2={y(100)} />
          <text className="axis" x={w - pad.r + 7} y={y(100) + 5} style={{ fontSize: 12 }}>
            100
          </text>
          <text x={w - pad.r + 7} y={y(index[last]!.index) + 2} fontSize="13" fontWeight="600">
            {dec(index[last]!.index, 0)}
          </text>
        </>
      )}
      <path d={line(plain)} fill="none" stroke="#9ba1a1" strokeWidth={compact ? 1.5 : 2} strokeLinejoin="round" />
      <path d={band} fill="var(--maroon-data)" opacity="0.16" />
      <path d={line(index.map((q) => q.index))} fill="none" stroke="var(--maroon-data)" strokeWidth={compact ? 2.5 : 3} strokeLinejoin="round" strokeLinecap="round" />
      {!compact && (
        <>
          <text x={x(last) + 10} y={y(index[last]!.index) - 2} fontSize="15" fontWeight="600">
            Like for like
          </text>
          <text x={x(last) + 10} y={y(index[last]!.index) + 17} fontSize="15">
            {dec(index[last]!.index)}
          </text>
          <text x={x(12) + 14} y={y(plain[12]!) - 8} fontSize="15" fill="#5c5c5c">
            Plain average
          </text>
          {index.map((q, i) => (
            <rect
              key={q.quarter}
              x={x(i) - (w - pad.l - pad.r) / index.length / 2}
              y={pad.t}
              width={(w - pad.l - pad.r) / index.length}
              height={h - pad.t - pad.b}
              fill="transparent"
              data-tip={`${quarterName(q.quarter)}\nLike for like ${dec(q.index)} (${dec(q.low)} to ${dec(q.high)})\nPlain average ${dec(plain[i]!)}, that is QAR ${int(q.average_price)} per m²\n${int(q.plots)} plots`}
            />
          ))}
        </>
      )}
    </svg>
  );
}

export interface Effect {
  name: string;
  value: number;
  low: number;
  high: number;
}

/** Effects with their 95% range. A range that crosses the line could also be no effect at all. */
export function Whiskers({ rows, form, min, max }: { rows: Effect[]; form: (v: number) => string; min: number; max: number }) {
  const x = (v: number) => (100 * (v - min)) / (max - min);
  return (
    <div className="whiskers">
      <ul>
        {rows.map((r) => {
          const sure = r.low > 0 || r.high < 0;
          return (
            <li key={r.name} className={sure ? 'sure' : undefined} data-tip={`${r.name}\n${form(r.value)}, 95% range ${form(r.low)} to ${form(r.high)}`}>
              <span className="name">{r.name}</span>
              <span className="lane">
                <i className="zero" style={{ left: `${x(0)}%` }} />
                <i className="line" style={{ left: `${x(r.low)}%`, width: `${x(r.high) - x(r.low)}%` }} />
                <i className="dot" style={{ left: `${x(r.value)}%` }} />
                <span className="val" style={{ left: `${x(r.high)}%` }}>
                  {form(r.value)}
                </span>
              </span>
            </li>
          );
        })}
      </ul>
      <p className="zero-name">The black line means no effect.</p>
    </div>
  );
}

/** Where the money went. The shade is the amount paid. */
export function MoneyMap({ rows }: { rows: Array<{ municipality: string; paid_12m: number; properties_12m: number; land_qar_per_m2: number }> }) {
  const most = Math.max(...rows.map((r) => r.paid_12m));
  const label: Record<string, [number, number, string]> = {
    Doha: [368, 392, 'Doha'],
    'Al Rayyan': [172, 470, 'Al Rayyan'],
    'Al Daayen': [330, 300, 'Al Daayen'],
    'Al Wakra': [330, 560, 'Al Wakra'],
    'Umm Slal': [262, 338, 'Umm Slal'],
    'Al Khor and Al Thakhira': [250, 200, 'Al Khor'],
    'Al Shamal': [210, 82, 'Al Shamal'],
    'Al Shahniya': [110, 330, 'Al Shahniya'],
  };
  const shapes = map.shapes as Record<string, { path: string; x: number; y: number }>;
  return (
    <svg viewBox={`-10 -10 ${map.width + 20} ${map.height + 20}`} style={{ maxHeight: '40rem' }} role="img" aria-label={`Paid for property in the last twelve months: ${rows.map((r) => `${r.municipality} ${qar(r.paid_12m)}`).join(', ')}`}>
      {rows.map((r) => {
        const s = shapes[r.municipality];
        if (!s) return null;
        const share = r.paid_12m / most;
        return (
          <path
            key={r.municipality}
            d={s.path}
            fill={`color-mix(in srgb, var(--maroon-data) ${Math.round(8 + 92 * share)}%, #fff)`}
            stroke="#fff"
            strokeWidth="1.4"
            data-tip={`${r.municipality}\n${qar(r.paid_12m)} paid for ${int(r.properties_12m)} properties\nMiddle price of land: QAR ${int(r.land_qar_per_m2)} per m²`}
          />
        );
      })}
      {rows.map((r) => {
        const s = shapes[r.municipality];
        const at = label[r.municipality];
        if (!s || !at) return null;
        const dark = r.paid_12m / most > 0.45;
        return (
          <text key={r.municipality} x={s.x} y={s.y} textAnchor="middle" fontSize="13" fontWeight="500" fill={dark ? '#fff' : '#000'} pointerEvents="none">
            {at[2]}
          </text>
        );
      })}
    </svg>
  );
}

/** Every week since July 2020 as one square: how much was registered, Eid, or nothing in the file. */
export function RegisterWeeks({ weeks }: { weeks: Array<{ week_start: string; properties: number; status: string }> }) {
  const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];
  const cell = 17;
  const w = 53 * cell + 56;
  const h = years.length * (cell + 7) + 26;
  const most = 190;
  return (
    <svg viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Weeks of the property register since July 2020. 302 weeks have deals, 10 were closed for Eid and 22 are missing from the open file.">
      {years.map((year, r) => (
        <text key={year} className="axis" x={0} y={r * (cell + 7) + 13}>
          {year}
        </text>
      ))}
      {['Jan', 'Apr', 'Jul', 'Oct'].map((m, i) => (
        <text key={m} className="axis" x={48 + i * 13 * cell} y={h - 6}>
          {m}
        </text>
      ))}
      {weeks.map((k) => {
        const [y, m, d] = k.week_start.split('-').map(Number) as [number, number, number];
        const col = Math.floor((Date.UTC(y, m - 1, d) - Date.UTC(y, 0, 1)) / 86_400_000 / 7);
        const x = 48 + col * cell;
        const top = years.indexOf(y) * (cell + 7);
        const size = cell - 3;
        const missing = k.status === 'missing from the file';
        const eid = k.status === 'closed for Eid';
        return (
          <rect
            key={k.week_start}
            x={x}
            y={top}
            width={size}
            height={size}
            fill={missing ? 'var(--maroon-data)' : eid ? '#fff' : `color-mix(in srgb, var(--gulf) ${Math.round(18 + 82 * Math.min(1, k.properties / most))}%, #fff)`}
            stroke={eid ? 'var(--date)' : 'none'}
            strokeWidth={eid ? 2 : 0}
            data-tip={`Week of ${date(k.week_start)}\n${missing ? 'No deals in the open file' : eid ? 'Closed for Eid' : `${int(k.properties)} properties registered`}`}
          />
        );
      })}
    </svg>
  );
}
