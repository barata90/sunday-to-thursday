'use client';

import { useState } from 'react';
import { date, dec, int, pct } from '@/lib/format';
import { averageWait, countersNeeded } from '@/lib/queue';
import type { SeasonWeek } from './charts';

export function Roster({ weeks }: { weeks: SeasonWeek[] }) {
  const [visitors, setVisitors] = useState(600);
  const [minutes, setMinutes] = useState(8);
  const [normalHours, setNormalHours] = useState(7);
  const [ramadanHours, setRamadanHours] = useState(5);
  const [wait, setWait] = useState(10);

  const ok = visitors > 0 && minutes > 0 && normalHours > 0 && ramadanHours > 0 && wait > 0 && visitors <= 20000 && minutes <= 120;
  const plan = weeks.map((w) => {
    const hours = w.week.startsWith('Ramadan') ? ramadanHours : normalHours;
    const perHour = (visitors * w.load) / hours;
    const counters = ok ? countersNeeded(perHour, minutes, wait) : 0;
    return { ...w, hours, perHour, counters, wait: ok ? averageWait(perHour, minutes, counters) : 0 };
  });
  const normal = ok ? countersNeeded(visitors / normalHours, minutes, wait) : 0;
  const first = plan.find((p) => p.week === 'Ramadan week 1')!;
  const most = Math.max(...plan.map((p) => p.counters), normal, 1);
  const change = first.counters - normal;

  const save = () => {
    const head = 'week,first_day,last_day,load,hours_open,visitors_per_day,visitors_per_hour,counters,average_wait_minutes';
    const lines = plan.map((p) => [p.week, p.first_day, p.last_day, p.load.toFixed(3), p.hours, Math.round(visitors * p.load), p.perHour.toFixed(1), p.counters, p.wait.toFixed(1)].join(','));
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([[head, ...lines].join('\n')], { type: 'text/csv' }));
    link.download = 'counters-ramadan-2027.csv';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };

  const field = (label: string, value: number, set: (v: number) => void, min = 1, max = 20000, step = 1) => (
    <label>
      <span>{label}</span>
      <input type="number" min={min} max={max} step={step} value={value} onChange={(e) => set(+e.target.value)} />
    </label>
  );

  return (
    <div className="tool">
      <h2>Plan your counters for Ramadan 2027</h2>
      <p className="soft">Put in your own service centre. Ramadan is expected to begin on 8 February 2027, one day more or less when the moon is seen.</p>
      <div className="fields">
        {field('Visitors on a normal day', visitors, setVisitors)}
        {field('Minutes for one visitor', minutes, setMinutes, 1, 120)}
        {field('Hours open on a normal day', normalHours, setNormalHours, 1, 24, 0.5)}
        {field('Hours open in Ramadan', ramadanHours, setRamadanHours, 1, 24, 0.5)}
        {field('Average wait we accept, in minutes', wait, setWait, 1, 120)}
      </div>
      {ok ? (
        <>
          <p className="result" aria-live="polite">
            A normal day needs {normal} counters. The first week of Ramadan needs {first.counters}
            {change > 0 ? ', although fewer people come.' : change < 0 ? `, ${-change} fewer.` : ', the same.'}
          </p>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Week</th>
                  <th>From</th>
                  <th className="r">Visitors a day</th>
                  <th className="r">Visitors an hour</th>
                  <th>Counters needed</th>
                </tr>
              </thead>
              <tbody>
                {plan.map((p) => (
                  <tr key={p.week}>
                    <td>{p.week.charAt(0).toUpperCase() + p.week.slice(1)}</td>
                    <td>{date(p.first_day, 'short')}</td>
                    <td className="r">
                      {int(visitors * p.load)} <span className="soft">({pct(p.load)})</span>
                    </td>
                    <td className="r">{dec(p.perHour, 0)}</td>
                    <td>
                      <span className="cell-bar">
                        <i style={{ width: `${(100 * p.counters) / most}%` }} className={p.counters > normal ? 'more' : undefined} />
                        <strong>{p.counters}</strong>
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="buttons after">
            <button type="button" className="button" onClick={save}>
              Save this plan as CSV
            </button>
          </div>
        </>
      ) : (
        <p className="result">Fill in every field with a number above zero.</p>
      )}
      <p className="soft small">The wait comes from the Erlang C formula, which assumes that people arrive at random through the day. If your mornings are busy, put in your busiest hour times the hours you are open.</p>
    </div>
  );
}
