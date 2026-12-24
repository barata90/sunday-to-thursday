import { Bars, Figure, Season } from '@/components/charts';
import { about, Brief, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { N } from '@/components/proof';
import { Roster } from '@/components/roster';
import { show, value, wednesday } from '@/lib/data';
import { date, dec, int, pct } from '@/lib/format';

export const metadata = about('wednesday', 'A staffing plan for Ramadan 2027 that counts from the moon and learned from eighteen Ramadans at a public counter in Qatar.');

export default function Page() {
  const weeks = wednesday.weeks;
  const eid = weeks.find((w) => w.week === 'the week of Eid')!;
  const peak = weeks.reduce((a, b) => (b.load > a.load ? b : a));
  return (
    <DayPage
      slug="wednesday"
      verdict={
        <p>
          Do not cut the counters. Visitors fall to <N id="ramadan_start_load" /> of a normal day, but public offices open for five hours instead of seven, so each open hour gets <N id="busier_per_hour" /> busier. Keep holidays away from the fourth week
          after Eid. That is the real peak, at <N id="ramadan_peak_load" />.
        </p>
      }
      picture={
        <div className="stack">
          <p className="small">Visitors in one open hour, if a normal day has 100</p>
          <Bars
            tight
            rows={[
              { label: 'Normal day, 100 visitors in 7 hours', value: 100 / 7, shown: dec(100 / 7) },
              { label: `Early Ramadan, ${dec(100 * value('ramadan_start_load'), 0)} visitors in 5 hours`, value: (100 * value('ramadan_start_load')) / 5, shown: dec((100 * value('ramadan_start_load')) / 5), look: 'ours' },
            ]}
          />
        </div>
      }
    >
      <section className="wrap block">
        <Figure
          says="Ramadan is quiet at first. The rush comes after Eid, and it stays for a month."
          note={
            <>
              First driving licences issued per open day by the Traffic Department, average of <N id="ramadans" /> Ramadans between 2005 and 2024. The line at 100% is a normal day of the same season. The dates are those expected for 2027. During Eid most
              days are closed, and the pale bar shows the few that were open.
            </>
          }
          table={{
            head: ['Week', 'From', 'Share of a normal day', 'Lowest year', 'Highest year'],
            rows: weeks.map((w) => [w.week, date(w.first_day), pct(w.load), pct(w.lowest), pct(w.highest)]),
          }}
        >
          <div className="scroll">
            <div style={{ minWidth: '46rem' }}>
              <Season weeks={weeks} />
            </div>
          </div>
        </Figure>
      </section>

      <section className="wrap block">
        <Roster weeks={weeks} />
      </section>

      <section className="wrap block split">
        <div className="stack">
          <h2>Last year&rsquo;s roster points at the wrong weeks</h2>
          <p>
            Ramadan comes about eleven days earlier every year. Copy last year&rsquo;s roster and the quiet weeks and the rush both land in the wrong place. This plan counts from the first and the last day of Ramadan, wherever they fall.
          </p>
          <p>
            I replayed <N id="moon_tests" /> Ramadans. Each time I made three plans six weeks ahead, using only the past, and compared them with what happened. Counting from the moon beat last year&rsquo;s roster <N id="moon_won" /> times out of{' '}
            <N id="moon_tests" />.
          </p>
          <p>
            Against a flat plan it won <N id="moon_beat_flat" /> times. In 2018 and 2023 the flat plan was slightly better.
          </p>
        </div>
        <Figure
          says="Visitors planned for the wrong day, of every 100"
          note="Average miss from two weeks before Ramadan to six weeks after it."
          table={{
            head: ['Ramadan', 'Counted from Ramadan', 'Last year’s roster', 'The same every week'],
            rows: wednesday.contest.map((c) => [String(c.ramadan), pct(c['counted from Ramadan'], 1), pct(c["last year's roster"], 1), pct(c['the same every week'], 1)]),
          }}
        >
          <Bars
            rows={[
              { label: 'Counted from Ramadan', value: value('moon_miss'), shown: show('moon_miss').replace('%', ''), look: 'ours' },
              { label: 'The same every week', value: value('flat_miss'), shown: show('flat_miss').replace('%', '') },
              { label: 'Last year’s roster', value: value('roster_miss'), shown: show('roster_miss').replace('%', '') },
            ]}
          />
        </Figure>
      </section>

      <Memo
        to="Operations"
        items={[
          <>
            Keep the normal number of counters in Ramadan. With shorter hours the queue gets longer even though fewer people come. The planner shows how much for your own centre.
          </>,
          <>
            Allow leave from {date(weeks[0]!.first_day, 'short')} to {date(weeks[2]!.last_day, 'short')} and in the week of Eid. The week just before Ramadan is busy already. From {date(weeks[10]!.first_day, 'short')} to{' '}
            {date(weeks[14]!.last_day, 'short')}, plan everybody in. The top week starts on {date(peak.first_day)}.
          </>,
          <>Make the roster by Ramadan week, not by date, and move it when the moon is sighted.</>,
          <>Move work that nobody waits for, such as filing and training, into the first two weeks of Ramadan, after closing time.</>,
        ]}
      />

      <TwoSides>
        <Sure>
          <p>
            Sure about the shape. The dip came in <N id="dips" /> of <N id="ramadans" /> years, and a second public counter agrees: on open days, property contracts fell to {pct(wednesday.second_counter)} of normal over{' '}
            {wednesday.second_counter_years} Ramadans.
          </p>
          <p>
            Less sure about a single week. In the peak week the years ranged from {pct(peak.lowest)} to {pct(peak.highest)}. Plan for the average and keep two people on call.
          </p>
          <p>
            The file counts licences, not people in a queue, and ends in February 2025. The two pandemic Ramadans are left out. Public offices work{' '}
            <a href="https://qna.org.qa/en/News-Area/News/2026-2/16/qatar-sets-reduced-working-hours-for-public-sector-during-ramadan">five hours a day in Ramadan</a> and{' '}
            <a href="https://thepeninsulaqatar.com/article/04/09/2024/cgb-announces-flexible-remote-work-system-for-qatar-government-sector">seven the rest of the year</a>. If your hours differ, change them in the planner.
          </p>
        </Sure>
        <Brief
          link="docs/briefs/wednesday-operations.md"
          rows={{
            decision: 'How many counters to staff in each week around Ramadan 2027.',
            measure: 'Visitors per open day, and the average wait it leads to.',
            success: 'The plan misses by less than last year’s roster in at least 9 of 12 past Ramadans.',
            outside: `The days of Eid. Most counters are closed, and the ${int(eid.years)} years with open days say little.`,
          }}
        />
      </TwoSides>

      <Workshop
        links={[
          ['The daily series in SQL', 'sql/12_counters.sql'],
          ['The seasonal shape and the contest', 'week/wednesday.py'],
          ['The queue formula', 'site/src/lib/queue.ts'],
          ['Notebook', 'notebooks/4_wednesday_ramadan.ipynb'],
          ['Method card', 'docs/methods/wednesday.md'],
        ]}
      >
        <p>
          <N id="licences" /> licences since 2005, from the open data of the Ministry of Interior. Dates of Ramadan follow the Umm al-Qura calendar, which can differ by a day from the sighting in Qatar. A normal day is the median of the open days in the seven
          weeks before the season and the seven weeks after it, so growth over the years does not blur the shape.
        </p>
      </Workshop>
    </DayPage>
  );
}
