import Link from '@/components/link';
import { Bars, Hundred, LandIndex, Season } from '@/components/charts';
import { Bottom, Top } from '@/components/chrome';
import { Leaf } from '@/components/leaf';
import { N } from '@/components/proof';
import { show, thursday, value, wednesday } from '@/lib/data';
import { DAYS, day, GITHUB, REPO, SATURDAY } from '@/lib/week';

const WHO = (slug: string) => {
  const d = day(slug);
  return (
    <p className="who">
      <strong>{d.name}</strong>
      {d.team}
    </p>
  );
};

export default function Home() {
  return (
    <>
      <Top here="/" />
      <main id="main">
        <div className="flag">
          <div className="wrap hero">
            <div className="hero-words">
              <h1>Five teams, five questions, one working week in Doha</h1>
              <div>
                <p className="lead">
                  In Qatar the week runs from Sunday to Thursday. On each day one team asks a question, and I answer it with real data: every property sale the Ministry of Justice has published since 2020, twenty years of Qatari driving licences, two
                  years of orders at a British wholesaler, and an email test on <N id="rows_email" /> American shoppers.
                </p>
                <p className="by">A work sample for the Data Science Analyst role in Qatar, by Barata Amrin.</p>
              </div>
            </div>
            <ul className="week">
              {[...DAYS, SATURDAY].map((d) => (
                <li key={d.slug}>
                  <Link href={`/${d.slug}`}>
                    <Leaf day={d} ask />
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <section className="wrap" aria-labelledby="answers">
          <h2 id="answers" className="hide">
            The answers
          </h2>
          <ul className="rows">
            <li>
              {WHO('sunday')}
              <div>
                <p className="answer">
                  Call the ones who are late by their own standards. <N id="list_hit" /> of every 100 customers on that list went quiet for the next 90 days. Among the 50 biggest customers it was <N id="biggest_hit" />.
                </p>
                <p>
                  <Link href="/sunday">See the list for any Sunday, and what happened next</Link>
                </p>
              </div>
              <div className="pair">
                <Hundred on={Math.round(100 * value('list_hit'))}>on the list went quiet</Hundred>
                <Hundred on={Math.round(100 * value('biggest_hit'))}>among the 50 biggest did</Hundred>
              </div>
            </li>
            <li>
              {WHO('monday')}
              <div>
                <p className="answer">
                  It worked. In two weeks, 1,000 customers who got the men&rsquo;s email spent <N id="men_per_1000" /> more than 1,000 who got nothing. Choosing the email by past purchases added nothing we could measure, so send that one to everybody.
                </p>
                <p>
                  <Link href="/monday">Read the test, or put in the numbers of your own</Link>
                </p>
              </div>
              <Bars
                tight
                rows={[
                  { label: 'Men’s email', value: value('men_per_1000'), shown: show('men_per_1000'), look: 'ours' },
                  { label: 'Women’s email', value: value('women_per_1000'), shown: show('women_per_1000') },
                ]}
              />
            </li>
            <li>
              {WHO('tuesday')}
              <div>
                <p className="answer">
                  Finance gets a price, a range, and the real deals behind both. The range held for <N id="range_kept" /> of every 100 sales that the method had never seen.
                </p>
                <p>
                  <Link href="/tuesday">Check the price of a plot or a house in Qatar</Link>
                </p>
              </div>
              <Hundred on={Math.round(100 * value('range_kept'))}>sold inside the range</Hundred>
            </li>
            <li>
              {WHO('wednesday')}
              <div>
                <p className="answer">
                  Do not cut the counters. Visitors fall to <N id="ramadan_start_load" /> of a normal day, but the doors are open for five hours instead of seven, so each hour gets busier. The real peak, <N id="ramadan_peak_load" />, comes a month after Eid.
                </p>
                <p>
                  <Link href="/wednesday">Plan the counters for Ramadan 2027</Link>
                </p>
              </div>
              <Season weeks={wednesday.weeks} compact />
            </li>
            <li>
              {WHO('thursday')}
              <div>
                <p className="answer">
                  Up. Land costs <N id="land_2026_on_2024" /> more than in 2024 when like is compared with like. The same file also offers four dramatic headlines, and all four are wrong.
                </p>
                <p>
                  <Link href="/thursday">Read the headlines I did not publish</Link>
                </p>
              </div>
              <LandIndex index={thursday.index} compact />
            </li>
          </ul>
        </section>

        <section className="wrap block split" aria-labelledby="check">
          <div className="stack">
            <h2 id="check">Do not take my word for it</h2>
            <p>
              Every underlined number on this site is a query. Press one, for example <N id="double_lines" />, and you see the SQL that produced it. Then run it again in your own browser, on the same rows.
            </p>
            <p>
              That <N id="double_lines" /> is how many order lines the wholesaler&rsquo;s file contains twice. Left in, they would have shown a record December that never happened.
            </p>
            <p>
              <Link href="/numbers">All the numbers with their queries</Link>
            </p>
          </div>
          <div className="stack">
            <h2>And on Saturday</h2>
            <p>
              The repository holds the pipeline that repeats all of this without me: fetch the new property deals, refuse a file that looks wrong, work everything out again, and stop if one published number no longer matches its query. It is written for AWS
              and Snowflake and was tested on emulators of both, not on paid accounts. A smaller version runs on GitHub every Saturday.
            </p>
            <p>
              <Link href="/saturday">How it runs, and what has been tested where</Link>
            </p>
          </div>
        </section>

        <section className="wall" aria-labelledby="report">
          <div className="wrap stack">
            <h2 id="report">The same week as a live report</h2>
            <p className="read">
              The report runs in NusaBI, a business intelligence tool that I built myself. Click a district, a month or a customer group and the whole page follows. The same measures also exist for Power BI, Tableau and Looker.
            </p>
            <a className="poster" href="/report">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/report.webp" width={1600} height={900} alt="The leadership page of the NusaBI report: key figures, a map of Qatar and the land price index" loading="lazy" />
            </a>
            <p>
              <a className="button solid" href="/report">
                Open the live report
              </a>
            </p>
          </div>
        </section>

        <section className="wrap block last split" aria-labelledby="who">
          <div className="stack">
            <h2 id="who">Who made this</h2>
            <p>
              I am Barata Amrin, a statistician and quantitative economist with more than ten years at Statistics Indonesia (BPS), where I work on quarterly regional accounts and economic models. I have taught statistics and econometrics. In 2026 I
              started a master&rsquo;s in artificial intelligence.
            </p>
            <p>
              More of my work is on <a href={GITHUB}>GitHub</a>. The code of this site is <a href={REPO}>there too</a>.
            </p>
          </div>
          <div className="stack">
            <h2>The job ad, line by line</h2>
            <p>The advert lists 16 responsibilities, 12 requirements and 11 things that would be nice to have. Each of them gets an answer, and most answers lead to the place where you can see it done.</p>
            <p>
              <Link className="button" href="/job-ad">
                Go through the job ad
              </Link>
            </p>
          </div>
        </section>
      </main>
      <Bottom />
    </>
  );
}
