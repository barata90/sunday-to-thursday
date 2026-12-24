import { BreakIt } from '@/components/break-it';
import { about, DayPage, Memo, Section, Sure, TwoSides, Workshop } from '@/components/day';
import { Definitions, Engines } from '@/components/dialects';
import { N } from '@/components/proof';
import { TextCheck } from '@/components/text-check';
import { claims, contract, definitions, tables, warehouses } from '@/lib/data';
import { int } from '@/lib/format';
import { file } from '@/lib/week';

export const metadata = about('saturday', 'A pipeline that repeats the whole week, refuses a file that looks wrong, and checks 92 published numbers before anybody reads them.');

const WHERE: Array<[part: string, where: string, open: string]> = [
  ['The five answers, this site and the live report', 'For real, on real data', 'Nothing'],
  ['The Saturday update on GitHub', 'On GitHub’s own machines. It ends with a pull request or an issue, so a person still decides', 'Nothing'],
  ['Snowflake: models, 92 queries, call list', 'On an emulator, through the official connector', 'A run on a paid or trial account. The guide for it takes a quarter of an hour'],
  ['AWS: the state machine and its four functions', 'In an emulator, from the same template, with the real functions and the real files', 'A deployment. One command, about a dollar a month by my estimate'],
  ['PostgreSQL and Spark', 'On the real open-source engines', 'Redshift and Databricks themselves, which build on them'],
  ['BigQuery', 'On an emulator', 'A run in Google Cloud'],
  ['Power BI, Tableau and Looker files', 'Checked with the published schemas of Microsoft and Tableau, and every formula was run on the data', 'Somebody has to open them in the programs'],
];

export default function Page() {
  const land = claims.land_2026_on_2024.snowflake;
  const engines = [
    { key: 'snowflake', name: 'Snowflake', stands: 'This is the original. It runs on an emulator through the official connector.', same: Object.keys(claims).length, asked: Object.keys(claims).length, sql: land },
    { key: 'spark', name: 'Databricks', stands: 'Run on Apache Spark 4.3.', same: warehouses.spark.same, asked: warehouses.spark.asked, sql: warehouses.spark.example },
    { key: 'bigquery', name: 'BigQuery', stands: 'Run on an emulator. BigQuery has no exact median, so the translation writes one.', same: warehouses.bigquery.same, asked: warehouses.bigquery.asked, sql: warehouses.bigquery.example },
    { key: 'postgres', name: 'PostgreSQL', stands: 'Run on PostgreSQL 16, whose language Amazon Redshift shares for the most part.', same: warehouses.postgres.same, asked: warehouses.postgres.asked, sql: warehouses.postgres.example },
    { key: 'duckdb', name: 'Your browser', stands: 'DuckDB, the engine that answers when you press a number on this site.', same: warehouses.duckdb.same, asked: warehouses.duckdb.asked, sql: warehouses.duckdb.example },
  ];
  const undated = tables.ledger.find((r) => r.reason === 'no date')!.lines;
  const ledger = (source: string) => tables.ledger.filter((r) => r.source === source);
  return (
    <DayPage
      slug="saturday"
      verdict={
        <p>
          Everything from Sunday to Thursday, once more, without me. A new file comes in, has to pass a check, and all five answers are worked out again. If something looks wrong, nothing is published and a person gets a message.
        </p>
      }
    >
      <section className="wrap block">
        <BreakIt tries={contract.tries} />
      </section>

      <section className="wrap block split">
        <h2>A wrong number is worse than a late one</h2>
        <div className="stack">
          <p>
            The property file has surprised me several times. Villas became houses without notice, whole weeks never arrived, and on a few days in 2026 two columns changed places, so that <N id="swapped_sales" /> buyers seemed to have paid 2,400 riyal or less. A program that trusts such a file publishes nonsense on time.
          </p>
          <p>
            So there are two levels. A fault that nobody can repair without looking, such as a missing column or other units, ends the run. What the program can put right, or what may simply be true, such as a new label, goes through with a note.
          </p>
          <p>
            Two alarms watch the pipeline. One rings when a run fails. The other rings when there was no run for a week, because a pipeline that never starts does not fail either.
          </p>
        </div>
      </section>

      <Section title="No row disappears in silence" id="rows" wall>
        <p className="read">
          Every row that is left out keeps its reason. Used and unused rows always add up to the file. Plots that were sold together at one price count once, so the property rows make <N id="prices_used" /> prices.
        </p>
        <div className="split even">
          {(
            [
              ['orders', 'Order lines of the wholesaler'],
              ['property', 'Rows of the property register, for prices'],
            ] as const
          ).map(([source, title]) => (
            <div key={source}>
              <table>
                <thead>
                  <tr>
                    <th>{title}</th>
                    <th className="r">Rows</th>
                  </tr>
                </thead>
                <tbody>
                  {ledger(source).map((r) => (
                    <tr key={r.reason}>
                      <td>{r.reason === 'used' ? <strong>Used</strong> : `Left out: ${r.reason}`}</td>
                      <td className="r">{int(r.lines)}</td>
                    </tr>
                  ))}
                  <tr>
                    <td>
                      <strong>In the file</strong>
                    </td>
                    <td className="r">
                      <strong>{int(ledger(source).reduce((sum, r) => sum + r.lines, 0))}</strong>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          ))}
        </div>
      </Section>

      <Section title="One question, five warehouses" id="warehouses">
        <div className="split">
          <div className="stack">
            <p>
              &ldquo;How much dearer is land than in 2024?&rdquo; The answer, <N id="land_2026_on_2024" />, is one of the 92 published numbers. I write each query once, in Snowflake&rsquo;s SQL. A script translates it for four other engines, runs it there and
              compares the answers.
            </p>
            <p className="soft">Teams change their warehouse more often than their questions. This shows what would survive the move.</p>
          </div>
          <Engines engines={engines} />
        </div>
      </Section>

      <Section title="One definition, four report tools" id="definitions">
        <div className="split">
          <div className="stack">
            <p>
              When each tool has its own formula, two reports show two numbers and the meeting is about which one is right. Here 17 key figures are defined once, in a <a href={file('bi/kpis.yaml')}>single file</a>. A script writes them for NusaBI, Power BI, Tableau
              and Looker.
            </p>
            <p>
              It paid off at once. The first comparison showed that my own report had left out the {int(undated)} sales without a date.
            </p>
            <ul className="files">
              <li>
                <a href="/report">Open the live report</a>
              </li>
              <li>
                <a href={file('bi/power-bi')}>Power BI project</a>
              </li>
              <li>
                <a href={file('bi/tableau/week.twbx')}>Tableau workbook</a>
              </li>
              <li>
                <a href={file('bi/looker')}>Looker project</a>
              </li>
              <li>
                <a href={file('excel/week.xlsx')}>Excel workbook</a>
              </li>
            </ul>
          </div>
          <Definitions rows={definitions} shown={Object.fromEntries(definitions.map((d) => [d.id, claims[d.id as keyof typeof claims].display]))} />
        </div>
      </Section>

      <section className="wrap block" id="draft">
        <TextCheck />
      </section>

      <section className="wrap block split" id="assistant">
        <h2>Ask it from Claude, Copilot or another assistant</h2>
        <div className="stack">
          <p>
            Assistants are good at writing and careless with numbers. This site offers them seven tools over the Model Context Protocol, one for each day and three that keep the numbers honest. The assistant quotes a published number with its meaning, or it says that there
            is none.
          </p>
          <pre>
            <code>{`{ "mcpServers": { "sunday-to-thursday": {
    "type": "http",
    "url": "https://sunday-to-thursday.vercel.app/api/mcp" } } }`}</code>
          </pre>
          <p>Then ask, for example: &ldquo;What is a fair price for 600 square metres of land in Al Wukair, and how sure are you?&rdquo;</p>
          <p className="soft small">The tools only read, and need no account. The same definitions are written as a semantic view for Snowflake, so that people can ask there in plain English.</p>
        </div>
      </section>

      <Section title="What has run where">
        <div className="scroll">
          <table className="where">
            <thead>
              <tr>
                <th>Part</th>
                <th>Where it has run</th>
                <th>What is still open</th>
              </tr>
            </thead>
            <tbody>
              {WHERE.map(([part, where, open]) => (
                <tr key={part}>
                  <td>{part}</td>
                  <td>{where}</td>
                  <td>{open}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Memo
        to="Engineering"
        items={[
          <>Put the check in front of the load. It is nine short functions, and it takes seconds.</>,
          <>Give each function access to its own folder only. The one that downloads must not be able to publish.</>,
          <>Agree on who gets the message on a Saturday evening. An alarm without a name is noise.</>,
        ]}
      />

      <TwoSides>
        <div className="stack">
          <h2>What it costs</h2>
          <p>
            By my estimate about a dollar a month on AWS, most of it for the stored secret, two alarms and the container image. A run takes a few minutes. On Snowflake the smallest warehouse stops after a minute without work, and a monitor ends it at five credits a month.
          </p>
          <p className="soft">These are estimates from the public price lists. I have not seen a bill for it.</p>
        </div>
        <Sure>
          <p>Sure that the steps work together. The test starts the state machine from the same template, on the real files, and compares the numbers at the end with this site.</p>
          <p>Less sure about the edges of a real account: quotas, permissions of a company, and the speed of a small warehouse. Emulators are polite about those.</p>
        </Sure>
      </TwoSides>

      <Workshop
        links={[
          ['The pipeline in AWS', 'aws/README.md'],
          ['The Snowflake scripts', 'snowflake/README.md'],
          ['The contract', 'week/quality.py'],
          ['Five engines', 'warehouses/README.md'],
          ['What to do when it stops', 'docs/runbook.md'],
          ['What could run better', 'docs/better-processes.md'],
          ['Every test', 'tests/'],
        ]}
      >
        <p>Python writes the infrastructure with the AWS CDK. The weekly job on GitHub uses the same functions, without a cloud account.</p>
      </Workshop>
    </DayPage>
  );
}
