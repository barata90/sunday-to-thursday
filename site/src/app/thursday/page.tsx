import { Figure, LandIndex, MoneyMap, RegisterWeeks } from '@/components/charts';
import { about, Brief, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { N } from '@/components/proof';
import { thursday } from '@/lib/data';
import { date, dec, int, pct, qar } from '@/lib/format';

export const metadata = about('thursday', 'Qatar’s property market in one page for the board, and four dramatic headlines that the same data offers and that are wrong.');

const quarter = (iso: string) => `Q${(Number(iso.slice(5, 7)) + 2) / 3} ${iso.slice(0, 4)}`;

export default function Page() {
  const up = thursday.change_2026_on_2024;
  const standing = thursday.watch_list.filter((d) => d.stands_out);
  const weeks = thursday.reconciliation.filter((r) => r.kind === 'week');
  return (
    <DayPage
      slug="thursday"
      verdict={
        <p>
          Up. Land in Qatar costs <N id="land_2026_on_2024" /> more than in 2024 when like is compared with like, after three flat years. The same file also offers a crash, a boom, a collapse and a record sale. All four are wrong, and it takes a check
          to see it.
        </p>
      }
    >
      <section className="wrap block">
        <Figure
          says="Like for like, land was flat until 2024 and has risen since. The plain average only shows which plots happened to be sold."
          note={
            <>
              Price per square metre of empty land, 2024 = 100. Like for like means that every plot is compared with the usual price of its own district. The band is the range in which the middle falls when the sales are drawn again. The rise since 2024 lies
              between {dec(up.low)}% and {dec(up.high)}%.
            </>
          }
          table={{
            head: ['Quarter', 'Plots', 'Like for like', 'Lowest', 'Highest', 'Plain average, QAR per m²'],
            rows: thursday.index.map((q) => [quarter(q.quarter), int(q.plots), dec(q.index), dec(q.low), dec(q.high), int(q.average_price)]),
          }}
        >
          <div className="scroll">
            <div style={{ minWidth: '42rem' }}>
              <LandIndex index={thursday.index} />
            </div>
          </div>
        </Figure>
      </section>

      <Section title="Four headlines I did not publish">
        <div className="press">
          <article>
            <h3>
              <s>Land prices crash by 19% in three months</s>
            </h3>
            <p>
              The average price of the plots sold did fall by <N id="false_crash" /> in the last quarter of 2023. Fewer expensive plots changed hands. The same districts got <N id="true_crash" /> cheaper.
            </p>
          </article>
          <article>
            <h3>
              <s>House sales more than triple</s>
            </h3>
            <p>
              The label &ldquo;House&rdquo; went from <N id="label_house_before" /> to <N id="label_house_after" /> sales in a year because the ministry now files villas under it. Villas fell from <N id="villas_before" /> to <N id="villas_after" />.
              Together they grew by <N id="houses_change" />.
            </p>
          </article>
          <article>
            <h3>
              <s>The market collapses in October 2025</s>
            </h3>
            <p>
              The open file has <N id="october_file" /> sales for that month. The ministry&rsquo;s own bulletin counted <N id="october_official" />. Whole weeks never reached the file.
            </p>
          </article>
          <article>
            <h3>
              <s>Plot sold for QAR 900 million</s>
            </h3>
            <p>
              The buyer paid <N id="small_share_paid" /> for 12 of its 2,400 shares. The file shows the value of the whole plot next to every share sold. Add those up and you report <N id="never_paid" /> that nobody ever paid.
            </p>
          </article>
        </div>
      </Section>

      <section className="wrap block">
        <Figure
          says={
            <>
              <N id="missing_weeks" /> weeks are missing from the open file, most of them since October 2025
            </>
          }
          note={
            <>
              One square is one week. Darker means more properties registered. Red squares have no sales in the file and no holiday to explain it. The outlined ones are Eid. A total that runs across a red square is too low. A middle price hardly
              notices, which is why the answer above is about prices.
            </>
          }
        >
          <div className="scroll">
            <div style={{ minWidth: '46rem' }}>
              <RegisterWeeks weeks={thursday.register_weeks} />
            </div>
          </div>
        </Figure>
      </section>

      <Section title="Two official totals, and both are right" id="totals" wall>
        <div className="split even">
          <div className="stack">
            <p>
              The ministry publishes a total every week and another every month, and they do not add up. For 12 to 23 July 2026 the weekly release said <N id="fortnight_whole" />. By the monthly method it was <N id="fortnight_paid" />.
            </p>
            <p>
              The file explains it. The weekly release counts the whole value of a property even when only a share is sold. The monthly bulletin counts what was paid. Once that is known, my totals match the ministry&rsquo;s: July and August 2026 to the
              riyal, and <N id="weekly_equal" /> of <N id="weekly_checked" /> weekly releases as well. The last one differs by <N id="weekly_gap" />, which is the value of a single sale whose columns are swapped in the file.
            </p>
            <p>A board that hears both numbers in one week should hear why in one sentence. That sentence is now in the report.</p>
          </div>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Month</th>
                  <th className="r">Worked out here</th>
                  <th className="r">Published by the ministry</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>July 2026</td>
                  <td className="r">
                    <N id="july_ours" />
                  </td>
                  <td className="r">
                    <N id="july_official" />
                  </td>
                </tr>
                <tr>
                  <td>August 2026</td>
                  <td className="r">
                    <N id="august_ours" />
                  </td>
                  <td className="r">
                    <N id="august_official" />
                  </td>
                </tr>
              </tbody>
            </table>
            <details className="fold">
              <summary>All {thursday.reconciliation.length} official totals I checked</summary>
              <table>
                <thead>
                  <tr>
                    <th>Period</th>
                    <th className="r">Official</th>
                    <th className="r">Paid</th>
                    <th className="r">Whole value</th>
                  </tr>
                </thead>
                <tbody>
                  {[...thursday.reconciliation.filter((r) => r.kind === 'month'), ...weeks].map((r) => (
                    <tr key={r.kind + r.first_day}>
                      <td>
                        <a href={r.source}>{r.kind === 'month' ? date(r.first_day, 'month') : `${date(r.first_day, 'short')} to ${date(r.last_day, 'short')} 2026`}</a>
                      </td>
                      <td className="r">{int(r.official_qar / 1e6)}</td>
                      <td className="r">{int(r.paid_qar / 1e6)}</td>
                      <td className="r">{int(r.whole_qar / 1e6)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="small soft">Million QAR. Months are compared with what was paid, weeks with the whole value. Where the file has fewer sales than the ministry counted, the total is lower too.</p>
            </details>
          </div>
        </div>
      </Section>

      <section className="wrap block split">
        <Figure
          says="Doha and Al Rayyan take most of the money"
          note="Paid for property in the twelve months to November 2026. Weeks that are missing from the file are missing here too."
          table={{
            head: ['Municipality', 'Properties', 'Paid', 'Middle price of land, QAR per m²'],
            rows: thursday.municipalities.map((m) => [m.municipality, int(m.properties_12m), qar(m.paid_12m), int(m.land_qar_per_m2)]),
          }}
        >
          <MoneyMap rows={thursday.municipalities} />
        </Figure>
        <div className="stack" id="watch">
          <h2>Two districts that deserve a phone call</h2>
          <p>
            The watch list compares <N id="districts_watched" /> districts with the rest of the country. Land rose by {dec(thursday.national_change)}% over the last twelve months. Two districts moved differently, even after allowing for the fact that nineteen
            were tested at once.
          </p>
          <p>
            <strong>Al Wukair</strong> fell by <N id="wukair_change" /> while <N id="wukair_plots" /> plots were sold, about twice as many as the year before. Somebody may be selling a whole subdivision.
          </p>
          <p>
            <strong>Izghawa 51</strong> rose by <N id="izghawa_change" />.
          </p>
          <p>The data shows that something happened there. The reason is a question for people who know the district.</p>
          <details className="fold">
            <summary>All districts on the list</summary>
            <table>
              <thead>
                <tr>
                  <th>District</th>
                  <th className="r">Plots before</th>
                  <th className="r">Plots since</th>
                  <th className="r">Change</th>
                </tr>
              </thead>
              <tbody>
                {thursday.watch_list.map((d) => (
                  <tr key={d.district}>
                    <td>{d.stands_out ? <strong>{d.district}</strong> : d.district}</td>
                    <td className="r">{d.before}</td>
                    <td className="r">{d.after}</td>
                    <td className="r">{dec(d.change)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </div>
      </section>

      <Memo
        to="the board"
        items={[
          <>The market is rising at a moderate pace. Land is {pct(up.value / 100, 1)} above 2024 and <N id="land_2026_on_2025" /> above 2025. Plan with that, and not with the average price.</>,
          <>Use one definition of the total in every board paper: money paid. Mention the weekly figure only with its explanation.</>,
          <>Ask for a call about Al Wukair before anybody buys or lends there.</>,
          <>Send the ministry the list of missing weeks. They have the data, and a complete file helps everybody who uses it. The letter is in the repository.</>,
        ]}
      />

      <TwoSides>
        <Sure>
          <p>
            Sure that prices rose. The range starts at {dec(up.low)}%, well above zero. The central bank&rsquo;s own property price index points the same way: it was <a href="https://www.arabnews.pk/node/2648538">8.7% higher in May 2026 than a year before</a>.
          </p>
          <p>
            Less sure about the last quarter. It has {int(thursday.index.at(-1)!.plots)} plots so far, and the range runs from {dec(thursday.index.at(-1)!.low)} to {dec(thursday.index.at(-1)!.high)}.
          </p>
          <p>{standing.length} of {thursday.watch_list.length} districts stand out. At a false discovery rate of 5%, one of twenty such alarms would be false in the long run.</p>
        </Sure>
        <Brief
          link="docs/briefs/thursday-leadership.md"
          rows={{
            decision: 'What the board says about the property market this quarter.',
            measure: 'The like for like price of land, and the money paid for property.',
            success: 'Every total on the page agrees with a figure the ministry has published, or the page says why it cannot.',
            outside: 'A forecast of prices. Twenty-six quarters are too few to test one honestly.',
          }}
        />
      </TwoSides>

      <Workshop
        links={[
          ['The market tables in SQL', 'sql/24_thursday.sql'],
          ['Index, watch list and checks', 'week/thursday.py'],
          ['Notebook', 'notebooks/5_thursday_market.ipynb'],
          ['Method card', 'docs/methods/thursday.md'],
          ['The letter to the ministry', 'docs/letter-to-the-ministry.md'],
          ['The board paper as PDF', '/thursday-board-paper.pdf'],
        ]}
      >
        <p>
          The index is the median distance of each plot from the usual price of its district, in logs, with 1,000 bootstrap draws per quarter. The watch list compares medians per district, keeps the false discovery rate at 5% and needs a gap of five points
          or more.
        </p>
        <p>
          <N id="part_sales" /> of the <N id="rows_property" /> rows sell only a share of a property. The file gives the share, so the money paid can be told from the value of the whole.
        </p>
      </Workshop>
    </DayPage>
  );
}
