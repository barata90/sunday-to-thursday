import { PlanTest, ReadTest } from '@/components/ab-tools';
import { Bars, Figure, Hundred, Whiskers } from '@/components/charts';
import { about, Brief, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { N } from '@/components/proof';
import { monday, show, value } from '@/lib/data';
import { dec, int, pct, signedUsd, usd } from '@/lib/format';

export const metadata = about('monday', 'An email test on 64,000 customers: what it earned, who should get the next one, and how to plan and read a test.');

const RANGES: Record<string, string> = { "men's range": 'bought men’s clothes before', "women's range": 'bought women’s clothes before', 'both ranges': 'bought both before' };

export default function Page() {
  const points = (email: string) =>
    ["men's range", "women's range", 'both ranges'].map((who) => {
      const e = monday.effects_by_past_purchase.find((x) => x.who === who && x.email === email && x.measure === 'visited')!;
      return { name: `${email.replace("'", '’')}, ${RANGES[who]}`, value: e.value, low: e.low, high: e.high };
    });
  const spend = monday.effects.filter((e) => e.measure === 'spend');
  const none = monday.groups.find((g) => g.email === 'No email')!;
  const men = monday.groups.find((g) => g.email === "Men's email")!;
  return (
    <DayPage
      slug="monday"
      verdict={
        <p>
          It worked. In two weeks, 1,000 customers who got the men&rsquo;s email spent <N id="men_per_1000" /> more than 1,000 who got nothing. The women&rsquo;s email brought <N id="women_per_1000" />. Matching the email to past purchases earned the same
          as sending the men&rsquo;s email to everybody, so take the simple plan.
        </p>
      }
      picture={
        <div className="stack">
          <p className="small">Extra sales for every 1,000 emails, in two weeks</p>
          <Bars
            tight
            rows={[
              { label: 'Men’s email', value: value('men_per_1000'), shown: show('men_per_1000'), look: 'ours' },
              { label: 'Women’s email', value: value('women_per_1000'), shown: show('women_per_1000') },
            ]}
          />
        </div>
      }
    >
      <section className="wrap block split">
        <div className="stack">
          <h2>What was tested</h2>
          <p>
            A clothing retailer drew <N id="rows_email" /> customers by chance into three groups. One got an email about men&rsquo;s clothes, one about women&rsquo;s clothes, one nothing. Then it watched for two weeks who visited, who bought, and for how
            much.
          </p>
          <p>Because chance made the groups, they differ in nothing but the email. So the difference in sales is what the email earned.</p>
        </div>
        <Figure
          says="Both emails brought sales. The men’s email brought more."
          note="Extra sales per customer in two weeks, compared with no email. The line is the 95% range."
          table={{ head: ['Email', 'Customers', 'Visited', 'Bought', 'Sales per customer'], rows: monday.groups.map((g) => [g.email.replace("'", '’'), int(g.customers), pct(g.visit_rate, 1), pct(g.buy_rate, 2), usd(g.spend_per_customer)]) }}
        >
          <Whiskers rows={spend.map((e) => ({ name: e.email.replace("'", '’'), value: e.value, low: e.low, high: e.high }))} form={(v) => usd(v)} min={-0.15} max={1.25} />
        </Figure>
      </section>

      <section className="wrap block split wide-left">
        <Figure
          says="The men’s email moved everybody. The women’s email did little for people who had only bought men’s clothes."
          note="Extra visitors for every 100 customers, compared with no email, by what they had bought in the past year."
          table={{
            head: ['Email and customer', 'Extra visitors per 100', 'Lowest', 'Highest'],
            rows: [...points("Men's email"), ...points("Women's email")].map((r) => [r.name, dec(100 * r.value), dec(100 * r.low), dec(100 * r.high)]),
          }}
        >
          <Whiskers rows={[...points("Men's email"), ...points("Women's email")]} form={(v) => `${v > 0 ? '+' : ''}${dec(100 * v)}`} min={-0.01} max={0.18} />
        </Figure>
        <div className="stack">
          <h2>Who gets the next one</h2>
          <p>
            It sounds clever to send each customer the email that fits. On this data it earns <N id="plan_match" /> per customer. The men&rsquo;s email to everybody earns <N id="plan_men" />.
          </p>
          <p>
            The gap is a cent, and it could be anything from {signedUsd(monday.matching_vs_everyone.low)} to {signedUsd(monday.matching_vs_everyone.high)}. A rule that needs customer data, code and upkeep should earn more than that.
          </p>
          <Bars
            tight
            rows={monday.plans.map((p) => ({ label: p.plan.replace("'", '’'), value: p.spend_per_customer, shown: usd(p.spend_per_customer), look: p.plan === "Men's email to everyone" ? 'ours' : undefined }))}
          />
        </div>
      </section>

      <section className="wrap block split even">
        <ReadTest a={{ people: none.customers, buyers: none.buyers }} b={{ people: men.customers, buyers: men.buyers }} />
        <PlanTest />
      </section>

      <Section title="Why nobody may look before the end" wall>
        <div className="split">
          <div className="stack">
            <p>
              I split the customers who got no email into two halves, {int(monday.false_alarms.tests)} times. Nothing differs between the halves, so every &ldquo;winner&rdquo; is a false alarm.
            </p>
            <p>
              Whoever looks once, at the end, is fooled in <N id="waiting" /> of the tests. Whoever looks every day for two weeks and stops at the first good result is fooled in <N id="peeking" />.
            </p>
          </div>
          <div className="pair">
            <Hundred on={Math.round(100 * value('waiting'))}>tests had a false winner with one look at the end</Hundred>
            <Hundred on={Math.round(100 * value('peeking'))}>had one with a look every day</Hundred>
          </div>
        </div>
      </Section>

      <Section title="The next test: does calling help?" id="next">
        <p className="read">Sunday&rsquo;s list finds customers who are about to stop. It cannot say whether a call keeps them. This test can, and I would run it before anybody celebrates.</p>
        <div className="scroll">
          <table>
            <tbody>
              {[
                ['Question', 'Do customers who get a call order again more often than customers who do not?'],
                ['Who', 'The 50 customers on the list each Sunday. A computer draws 25 to call. The other 25 are left alone.'],
                ['Main measure', 'Ordered at least once in the 90 days after that Sunday. One measure, fixed now.'],
                ['Guardrails', 'Complaints, and requests not to be called again. If either doubles, the test stops.'],
                ['Size', <>{<N key="s" id="call_test_size" />} customers in each group, to notice ten fewer losses in 100 four times out of five. That is {<N key="w" id="call_test_sundays" />} Sundays.</>],
                ['When we look', 'Once, 90 days after the last Sunday. Only the guardrails are watched every week.'],
                ['If it works', 'Every account manager gets the list, and we test what to say.'],
                ['If it does not', 'We stop calling and spend the hours elsewhere. That is worth knowing too.'],
              ].map(([k, v], i) => (
                <tr key={i}>
                  <th scope="row" style={{ minWidth: '8.5rem' }}>
                    {k}
                  </th>
                  <td>{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Memo
        to="Product and Marketing"
        items={[
          <>Send the men&rsquo;s email to everybody next time. Do not build the matching rule.</>,
          <>
            Keep one customer in ten without any email, always. That small group is the only way to know what the emails still earn a year from now.
          </>,
          <>Write down the measure, the size and the day of the look before each test. The planner above gives the size.</>,
        ]}
      />

      <TwoSides>
        <Sure>
          <p>
            Sure that the men&rsquo;s email pays: the range is <N id="men_effect_low" /> to <N id="men_effect_high" /> per customer. The groups are as equal in size as chance would make them (p = {dec(monday.fair_split, 2)}), so the draw was sound.
          </p>
          <p>
            Less sure about the money per group of customers. Only about one in a hundred buys at all, so I read the groups by visits, where there is more to see, and treat the sales per group as a hint.
          </p>
          <p>The test ran for two weeks in America, years ago. It shows how to decide. For the size of the effect in Qatar we would run our own.</p>
        </Sure>
        <Brief
          link="docs/briefs/monday-product.md"
          rows={{
            decision: 'Which email goes to whom in the next campaign.',
            measure: 'Sales per customer in the two weeks after the email, against customers who got none.',
            success: 'The 95% range of the extra sales lies above zero, and above the cost of sending.',
            outside: 'Opens and clicks. They tell us that somebody looked, not that the email earned anything.',
          }}
        />
      </TwoSides>

      <Workshop
        links={[
          ['The groups in SQL', 'sql/21_monday.sql'],
          ['Effects, plans and the peeking simulation', 'week/monday.py'],
          ['The formulas behind the two tools', 'site/src/lib/test.ts'],
          ['Notebook', 'notebooks/2_monday_experiment.ipynb'],
          ['Method card', 'docs/methods/monday.md'],
        ]}
      >
        <p>
          Differences use Welch&rsquo;s test. The value of a plan counts only customers who, by chance, received what the plan would have sent them, weighted by one over the share of that email. Its range comes from 2,000 bootstrap draws.
        </p>
        <p>
          The data is Kevin Hillstrom&rsquo;s MineThatData e-mail challenge of 2008. It has no stated licence, so the repository holds only totals and the pipeline downloads the original.
        </p>
      </Workshop>
    </DayPage>
  );
}
