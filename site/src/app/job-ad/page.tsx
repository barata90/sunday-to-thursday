import type { Metadata } from 'next';
import Link from '@/components/link';
import { Bottom, Top } from '@/components/chrome';
import { DUTIES, type Line, PREFERRED, REQUIRED, SKILLS } from '@/lib/job-ad';
import { LINKEDIN } from '@/lib/week';

const title = 'The job ad, line by line';
const description = 'Every duty, requirement, preference and skill in the advertisement for a Data Science Analyst in Qatar, with the work that answers it.';
export const metadata: Metadata = { title, description, openGraph: { title, description } };

const PARTS: Array<[id: string, title: string, lines: Line[]]> = [
  ['duties', 'What the job does', DUTIES],
  ['required', 'What it requires', REQUIRED],
  ['preferred', 'What it prefers', PREFERRED],
  ['skills', 'The skills on LinkedIn', SKILLS],
];

export default function Page() {
  const lines = PARTS.reduce((sum, [, , l]) => sum + l.length, 0);
  return (
    <>
      <Top here="/job-ad" />
      <main id="main">
        <div className="flag">
          <div className="wrap page-top">
            <h1>The job ad, line by line</h1>
            <p className="lead">Data Science Analyst, Qatar, remote. The advertisement has {lines} lines. This page answers each of them, and says so where something has not been tried for real.</p>
          </div>
        </div>
        <section className="wrap block split even" aria-labelledby="short">
          <div className="stack">
            <h2 id="short">If you are in a hurry</h2>
            <ul className="times">
              <li>
                <strong>Two minutes</strong>
                <span>
                  <Link href="/">The first page</Link>. Five questions, five answers.
                </span>
              </li>
              <li>
                <strong>Five minutes</strong>
                <span>
                  <Link href="/tuesday">Check a price in Qatar</Link>, then <Link href="/saturday">break the file</Link> and see the pipeline refuse it.
                </span>
              </li>
              <li>
                <strong>Twenty minutes</strong>
                <span>
                  <a href="/report">The live report</a>, one of the notebooks, and <Link href="/numbers">all queries in your own browser</Link>.
                </span>
              </li>
            </ul>
          </div>
          <div className="stack">
            <h2>Who made it</h2>
            <p>
              Barata Amrin, a statistician with more than ten years at Statistics Indonesia (BPS), where official numbers get a definition, an owner and a revision policy before anybody sees them. I build my own tools, and NusaBI is one of them.
            </p>
            <p>
              <a href={LINKEDIN}>Write to me on LinkedIn</a>
            </p>
          </div>
        </section>
        {PARTS.map(([id, name, list]) => (
          <section key={id} id={id} className="wrap block">
            <h2>{name}</h2>
            <ul className="ad">
              {list.map(([asked, answer]) => (
                <li key={asked}>
                  <p className="asked">{asked}</p>
                  <p>{answer}</p>
                </li>
              ))}
            </ul>
          </section>
        ))}
        <div className="last" />
      </main>
      <Bottom />
    </>
  );
}
