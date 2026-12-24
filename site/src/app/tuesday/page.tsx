import { Figure, Hundred, Promised } from '@/components/charts';
import { about, Brief, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { PriceCheck } from '@/components/price-check';
import { N } from '@/components/proof';
import { tuesday, value } from '@/lib/data';
import { date, dec, int, pct } from '@/lib/format';

export const metadata = about('tuesday', 'A price check for land and houses in Qatar: a price, a range that keeps its promise, and the real sales behind both.');

const NAMES: Record<string, string> = { Land: 'Empty land', House: 'Houses and villas', Building: 'Whole buildings' };

export default function Page() {
  const kinds = ['Land', 'House', 'Building'].map((k) => tuesday.kinds.find((x) => x.kind === k)!);
  const months = tuesday.months;
  const kept = months.filter((m) => m.inside >= m.low && m.inside <= m.high).length;
  return (
    <DayPage
      slug="tuesday"
      verdict={
        <p>
          Finance gets a price, a range, and the real sales behind both. I tried it on <N id="price_tests" /> sales it had never seen, and <N id="range_kept" /> of every 100 fell inside the range. That is exactly what the range promises. For land the
          middle price is typically off by <N id="land_miss" />, for houses by <N id="house_miss" />.
        </p>
      }
      picture={
        <div className="pair">
          <Hundred on={Math.round(100 * value('range_kept'))}>sales fell inside the range. The promise was 80.</Hundred>
        </div>
      }
    >
      <section className="wrap block">
        <PriceCheck />
      </section>

      <section className="wrap block split">
        <h2>How it gets to a price</h2>
        <div className="stack">
          <p>
            The way a good valuer starts: look at what the neighbours paid. It takes the last {kinds[0]!.look_back} sales of land in the same district, or the last {kinds[1]!.look_back} for houses. Each price is moved to the size you ask about, because
            large plots sell for less per square metre. New sales and sales of a similar size weigh more. The middle one is the price.
          </p>
          <p>
            The range comes from the method&rsquo;s own mistakes. I measured how far it was off in the year to November 2025, kept the middle 80%, and then tested that range on the twelve months after.
          </p>
          <p>Nothing is hidden. A credit officer can read the same eight sales as the computer and disagree with one of them.</p>
        </div>
      </section>

      <section className="wrap block">
        <Figure
          says={`The promise held in ${kept === months.length ? `every one of ${months.length} months` : `${kept} of ${months.length} months`}, so it is not a lucky average`}
          note="Share of land and house sales inside the range, December 2025 to November 2026. The grey band is where a true 80% would land by chance in 95 of 100 months. A dot outside the band is the signal to refit."
          table={{ head: ['Month', 'Sales', 'Inside the range'], rows: months.map((m) => [date(m.month, 'month'), int(m.deals), pct(m.inside, 1)]) }}
        >
          <div className="scroll">
            <div style={{ minWidth: '40rem' }}>
              <Promised months={months} promise={tuesday.promise} />
            </div>
          </div>
        </Figure>
      </section>

      <Section title="Machine learning did not do better here">
        <p className="read">
          I let boosted trees correct the same price, trained again every month on every earlier sale. For land and houses the typical miss stayed where it was. A list of neighbours that anybody can read wins that draw.
        </p>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>What is sold</th>
                <th className="r">Sales tested</th>
                <th className="r">Inside the range</th>
                <th className="r">Typical miss</th>
                <th className="r">Typical miss, boosted trees</th>
                <th>Use it for</th>
              </tr>
            </thead>
            <tbody>
              {kinds.map((k) => (
                <tr key={k.kind}>
                  <td>
                    <strong>{NAMES[k.kind]}</strong>
                  </td>
                  <td className="r">{int(k.deals)}</td>
                  <td className="r">{pct(k.inside)}</td>
                  <td className="r">{pct(k.typical_miss, 1)}</td>
                  <td className="r">{pct(k.trees_typical_miss, 1)}</td>
                  <td>{k.kind === 'Land' ? 'A first price, and a check on a valuation' : k.kind === 'House' ? 'A check on a valuation' : 'Only to prepare questions for a valuer'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Memo
        to="Finance"
        items={[
          <>
            Check every price, and send a valuer where the price falls outside the range. In the test year that was <N id="outside_range" /> of <N id="price_tests" /> sales, so four of five visits could wait.
          </>,
          <>Base the loan on the low end of the range when the building cannot be inspected. The tool shows both numbers.</>,
          <>Do not use it for whole buildings. The typical miss there is {pct(kinds[2]!.typical_miss)}, because rent and tenants decide the price and the register knows neither.</>,
          <>Look at the monthly chart above once a month. It takes a minute, and it tells you when to stop trusting the tool.</>,
        ]}
      />

      <TwoSides>
        <Sure>
          <p>Sure about the range for land and houses. It was fixed before the test year began and held month after month.</p>
          <p>
            Not sure about a single house. The register gives the size of the plot and the price, and nothing about the age, the rooms or the state of the building. That is why houses miss by {pct(kinds[1]!.typical_miss)} and land by{' '}
            {pct(kinds[0]!.typical_miss)}.
          </p>
          <p>
            The prices are those written in the contract. {dec(100 * (1 - value('prices_used') / value('rows_property')), 0)}% of the rows are left out because they have no date, no district, an impossible price, or sell several plots at once.
          </p>
        </Sure>
        <Brief
          link="docs/briefs/tuesday-finance.md"
          rows={{
            decision: 'Accept a price as it is, or send a valuer first.',
            measure: 'Share of real prices inside the range, and the typical miss of the middle price.',
            success: 'At least 78 of 100 sales inside a range that promises 80, in total and for land and houses apart.',
            outside: 'Apartments. They are published in another file with too few sales per tower.',
          }}
        />
      </TwoSides>

      <Workshop
        links={[
          ['The cleaning in SQL', 'sql/10_property.sql'],
          ['The method, its tuning and the test', 'week/tuesday.py'],
          ['The same method in the browser', 'site/src/lib/price.ts'],
          ['Notebook', 'notebooks/3_tuesday_prices.ipynb'],
          ['Method card', 'docs/methods/tuesday.md'],
        ]}
      >
        <p>
          <N id="prices_used" /> usable prices out of <N id="rows_property" /> rows. The estimate is a weighted median of the log price per square metre. Settings and the 80% range were chosen on December 2024 to November 2025 and judged on the year after.
          Only sales before the day in question are ever used.
        </p>
        <p>The Python and the TypeScript version are compared on 300 sales in the tests, so the tool on this page gives the price that was tested.</p>
      </Workshop>
    </DayPage>
  );
}
