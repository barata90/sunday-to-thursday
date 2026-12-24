import { CallList } from '@/components/call-list';
import { Bars, Figure, Hundred } from '@/components/charts';
import { about, Brief, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { OwnOrders } from '@/components/own-orders';
import { N } from '@/components/proof';
import { sunday, value } from '@/lib/data';
import { dec, gbp, int, pct } from '@/lib/format';

export const metadata = about('sunday', 'A weekly call list that compares each customer with its own habit, checked on 40 Sundays against what happened next.');

const WORDS: Record<string, string> = {
  'perfect foresight': 'A crystal ball',
  'this list': 'This list',
  'boosted trees': 'Boosted trees (LightGBM)',
  'textbook RFM': 'A textbook RFM table',
  'the 50 biggest': 'The 50 biggest',
  'the 50 quietest': 'The 50 quietest',
  '50 at random': '50 at random',
};
const ACTIONS: Record<string, [who: string, action: string, owner: string]> = {
  'Call first': ['Big, and late', 'A call this week, starting with the product they order most', 'Account manager'],
  'Look after': ['Big, on time', 'Nothing urgent. A thank-you and early news of new products', 'Account manager'],
  'Write to': ['Small, and late', 'An automatic email. A call would cost more than it brings', 'Marketing'],
  'Let grow': ['Small, on time', 'Leave them in the normal newsletter', 'Marketing'],
};

export default function Page() {
  const best = sunday.methods.find((m) => m.method === 'perfect foresight')!;
  return (
    <DayPage
      slug="sunday"
      verdict={
          <p>
            Call the ones who are late by their own standards, biggest first. On <N id="sundays" /> Sundays in a row, <N id="list_hit" /> of every 100 customers on that list ordered nothing for the next 90 days. Among the 50 biggest customers it was{' '}
            <N id="biggest_hit" />.
          </p>
      }
      picture={
        <div className="pair">
          <Hundred on={Math.round(100 * value('list_hit'))}>on the list ordered nothing in the next 90 days</Hundred>
          <Hundred on={Math.round(100 * value('biggest_hit'))}>of the biggest customers ordered nothing</Hundred>
        </div>
      }
    >
      <section className="wrap block split">
        <h2>Why the biggest are the wrong ones to call</h2>
        <div className="stack">
          <p>
            It feels natural to call the largest customers first. Those rarely leave. The money is lost further down, with customers who used to order every two weeks and have been silent for two months.
          </p>
          <p>
            So the list looks at each customer&rsquo;s own rhythm. Twenty days of silence means nothing for somebody who orders four times a year. For a weekly customer it is a warning. Everyone who is late gets a chance of stopping, and that chance times
            their usual spending sets the order of the calls.
          </p>
          <p className="soft">
            No company in Qatar publishes its customers, so these are the real orders of a British wholesaler of gifts: <N id="rows_orders" /> lines over two years.
          </p>
        </div>
      </section>

      <section className="wrap block">
        <CallList atStake={value('list_per_call')} />
      </section>

      <section className="wrap block">
        <Figure
          says={
            <>
              One call from this list reaches <N id="list_per_call" /> of sales that are about to stop. A call to one of the biggest customers reaches <N id="biggest_per_call" />.
            </>
          }
          note={
            <>
              Average over {int(sunday.sundays * 50)} calls per method. Usual 90-day sales of the customers who then ordered nothing for 90 days. The crystal ball knows the future and shows the most that fifty calls could ever reach. The list won
              against the 50 biggest on <N id="weeks_won" /> of <N id="sundays" /> Sundays.
            </>
          }
          table={{ head: ['Method', 'Sales at stake per call', 'Stopped, of 100 called', 'Share of all lost sales reached'], rows: sunday.methods.map((m) => [WORDS[m.method]!, gbp(m.per_call), dec(100 * m.stopped_share, 0), pct(m.reached_share)]) }}
        >
          <Bars
            rows={sunday.methods.map((m) => ({
              label: WORDS[m.method]!,
              value: m.per_call,
              shown: gbp(m.per_call),
              look: m.method === 'this list' ? 'ours' : m === best ? 'bound' : undefined,
              tip: `${WORDS[m.method]}\n${gbp(m.per_call)} at stake per call\n${dec(100 * m.stopped_share, 0)} of 100 called ordered nothing`,
            }))}
          />
        </Figure>
      </section>

      <Section title="Four groups, four different things to do" id="groups">
        <p className="read">
          Two questions make the groups. Is the customer among the biggest fifth? Has the silence lasted one and a half times as long as usual? The numbers are an average Sunday with <N id="customers_per_sunday" /> regular customers.
        </p>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Group</th>
                <th>Who they are</th>
                <th className="r">Customers</th>
                <th className="r">Stop within 90 days</th>
                <th>What to do</th>
                <th>Who does it</th>
              </tr>
            </thead>
            <tbody>
              {sunday.segments.map((s) => {
                const [who, action, owner] = ACTIONS[s.segment]!;
                return (
                  <tr key={s.segment}>
                    <td>
                      <strong>{s.segment}</strong>
                    </td>
                    <td>{who}</td>
                    <td className="r">{int(s.customers)}</td>
                    <td className="r">{pct(s.stopped)}</td>
                    <td>{action}</td>
                    <td>{owner}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </Section>

      <Memo
        to="Commercial"
        items={[
          <>
            Give the account managers this list on Sunday morning. Fifty calls cover <N id="list_customer_share" /> of the customers and <N id="list_share" /> of the sales that are about to stop.
          </>,
          <>Stop calling the biggest customers just because they are big. Call them when they are late.</>,
          <>
            Before we claim a single pound, test it. Draw half of the list by chance and call only that half. <N id="call_test_size" /> customers in each half are enough to notice ten fewer losses in 100, which takes <N id="call_test_sundays" /> Sundays.
            The test plan is on <a href="/monday#next">Monday&rsquo;s page</a>.
          </>,
        ]}
      />

      <TwoSides>
        <Sure>
          <p>
            Sure that the list finds them. It beat the 50 biggest by {gbp(sunday.edge.value)} per call, with a 95% range of {gbp(sunday.edge.low)} to {gbp(sunday.edge.high)}. Every Sunday was judged with a model that had seen only earlier Sundays.
          </p>
          <p>
            Not sure that a phone call saves them. Nobody in this file was called, so the file cannot say. That is why the test comes first.
          </p>
          <p>
            Below a chance of about 40% the model is too calm: of the customers it gave {pct(sunday.calibration[1]!.said)}, {pct(sunday.calibration[1]!.happened)} stopped. The order of the calls is not affected.
          </p>
        </Sure>
        <Brief
          link="docs/briefs/sunday-commercial.md"
          rows={{
            decision: 'Which 50 customers the account managers call in the coming week.',
            measure: 'Usual 90-day sales of the called customers who order nothing in the next 90 days.',
            success: 'The list reaches more of that money than calling the 50 biggest, on at least 9 of 10 Sundays.',
            outside: 'Customers with fewer than four orders. They have no rhythm yet, so nobody can say they are late.',
          }}
        />
      </TwoSides>

      <section className="wrap block">
        <OwnOrders weights={sunday.weights} season={sunday.season_today} sampleDay={sunday.last_sunday} />
      </section>

      <Workshop
        links={[
          ['The features in SQL', 'sql/20_sunday.sql'],
          ['The cleaning in SQL', 'sql/11_customers.sql'],
          ['The model and the backtest', 'week/sunday.py'],
          ['Notebook', 'notebooks/1_sunday_customers.ipynb'],
          ['Method card', 'docs/methods/sunday.md'],
        ]}
      >
        <p>
          The model is a logistic regression with seven inputs. Boosted trees reached <N id="trees_per_call" /> per call against <N id="list_per_call" />, and ranked customers a little worse (area under the curve {dec(sunday.auc.chance_trees, 2)} against{' '}
          {dec(sunday.auc.chance, 2)}), so the simple model stays. Its whole equation fits in one SQL query.
        </p>
        <p>
          The original workbook holds the first nine days of December 2010 on two sheets. That is <N id="double_lines" /> lines counted twice. They are left out, with the reason written next to every line, and <N id="order_lines_used" /> remain.
        </p>
      </Workshop>
    </DayPage>
  );
}
