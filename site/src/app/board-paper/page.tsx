import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import { LandIndex, Season } from '@/components/charts';
import { show, thursday, value, wednesday } from '@/lib/data';
import { dec, usd } from '@/lib/format';

export const metadata: Metadata = { title: 'The week on one page', description: 'The five answers of the week and the decision that each one asks for, on one page for the board.' };

/** One sheet of paper. `npm run paper` prints it to public/thursday-board-paper.pdf. */
export default function Page() {
  const range = thursday.change_2026_on_2024;
  const thousand = (name: 'men_effect_low' | 'men_effect_high') => usd(1000 * Number(value(name).toFixed(2)), 0);
  const rows: Array<[day: string, team: string, finding: ReactNode, decision: string]> = [
    [
      'Sunday',
      'Commercial',
      <>
        <strong>Call the customers who are late by their own standards.</strong> On {show('sundays')} Sundays, {show('list_hit')} of 100 on that list ordered nothing for the next 90 days. Among the 50 biggest customers it was {show('biggest_hit')}.
      </>,
      `Approve a test over ${show('call_test_sundays')} Sundays in which half of the list is called. Only that shows whether a call keeps a customer.`,
    ],
    [
      'Monday',
      'Product and marketing',
      <>
        <strong>The men&rsquo;s email worked.</strong> It brought {show('men_per_1000')} of extra sales per 1,000 customers, in a range of {thousand('men_effect_low')} to {thousand('men_effect_high')}. Matching emails to past purchases added nothing we could measure.
      </>,
      'Send that email to everybody next time, and keep one customer in ten without any. Do not build a matching rule.',
    ],
    [
      'Tuesday',
      'Finance',
      <>
        <strong>Every price comes with a range.</strong> It held for {show('range_kept')} of 100 sales that the method had never seen. The typical miss is {show('land_miss')} for land and {show('house_miss')} for houses.
      </>,
      'Let the range decide which offers a valuer sees first.',
    ],
    [
      'Wednesday',
      'Operations',
      <>
        <strong>Ramadan needs as many counters as a normal month.</strong> Visitors fall to {show('ramadan_start_load')}, but offices open five hours instead of seven, so each hour gets {show('busier_per_hour')} busier. The peak, {show('ramadan_peak_load')}, comes a month after Eid.
      </>,
      'Keep the counters staffed in Ramadan, and approve no long leave for the week of 6 April 2027.',
    ],
    [
      'Thursday',
      'Leadership',
      <>
        <strong>Land costs {show('land_2026_on_2024')} more than in 2024,</strong> like for like, in a range of {dec(range.low)}% to {dec(range.high)}%. The crash, the boom and the record sale that the same file suggests did not happen.
      </>,
      `Quote what was paid, as the ministry's monthly bulletin does. The whole value of all properties is ${show('never_paid')} higher.`,
    ],
  ];
  return (
    <main id="main" className="sheet">
      <div className="flag">
        <div className="sheet-top">
          <h1>The week on one page</h1>
          <p>For the board, Thursday 24 December 2026</p>
        </div>
      </div>
      <div className="sheet-body">
        <p className="sheet-lead">Land is dearer than in 2024 and nothing points to a crash. Four other questions are ready for a decision, and one of them needs a test first.</p>
        <div className="sheet-charts">
          <figure>
            <figcaption>Price of land, 2024 = 100. Red compares like with like, grey is the plain average.</figcaption>
            <LandIndex index={thursday.index} compact />
          </figure>
          <figure>
            <figcaption>Visitors per week around Ramadan 2027. The dashed line is a normal day.</figcaption>
            <Season weeks={wednesday.weeks} compact />
          </figure>
        </div>
        <table>
          <thead>
            <tr>
              <th>Team</th>
              <th>What we found</th>
              <th>What we ask the board</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([day, team, finding, decision]) => (
              <tr key={day}>
                <td>
                  <strong>{day}</strong>
                  {team}
                </td>
                <td>{finding}</td>
                <td>{decision}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="sheet-doubt">
          <h2>What could be wrong</h2>
          <ul>
            <li>The customers and the email test come from Britain and America. The method carries over, the size of an effect has to be measured here.</li>
            <li>{show('missing_weeks')} weeks are missing from the property register, so totals are too low. Middle prices hardly notice.</li>
            <li>Driving licences stand in for visitors at a counter. One past Ramadan of tickets should replace them.</li>
          </ul>
        </div>
        <p className="sheet-foot">
          Work sample by Barata Amrin. The board is imagined, the data is real: Ministry of Justice and Ministry of Interior of Qatar, Online Retail II, MineThatData. The queries behind the numbers are on sunday-to-thursday.vercel.app.
        </p>
      </div>
    </main>
  );
}
