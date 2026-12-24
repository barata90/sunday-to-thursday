import type { Metadata } from 'next';
import Link from '@/components/link';
import type { ReactNode } from 'react';
import { DAYS, day, file, SATURDAY } from '@/lib/week';
import { Bottom, Top } from './chrome';
import { Leaf } from './leaf';

export const about = (slug: string, description: string): Metadata => {
  const d = day(slug);
  return { title: `${d.name}: ${d.question}`, description, openGraph: { title: `${d.name}: ${d.question}`, description } };
};

/** Every day has the same shape: the question, the answer, a tool to use it, the evidence, what to do, and how sure I am. */
export function DayPage({ slug, verdict, picture, children }: { slug: string; verdict: ReactNode; picture?: ReactNode; children: ReactNode }) {
  const d = day(slug);
  const week = [...DAYS, SATURDAY];
  const at = week.indexOf(d);
  const before = week[at - 1];
  const after = week[at + 1];
  return (
    <>
      <Top here={`/${slug}`} />
      <main id="main">
        <div className="flag">
          <div className="wrap day-top">
            <Leaf day={d} />
            <div>
              <p className="team">{d.team} asks:</p>
              <h1>{d.question}</h1>
            </div>
          </div>
        </div>
        <div className="wrap block">
          <div className={picture ? 'answer-row with-picture' : 'answer-row'}>
            <div className="verdict">{verdict}</div>
            {picture}
          </div>
        </div>
        {children}
        <nav className="wrap" aria-label="Previous and next day">
          <div className="next-day">
            {before ? <Link href={`/${before.slug}`}>Back to {before.name}</Link> : <Link href="/">Back to the week</Link>}
            {after ? (
              <Link href={`/${after.slug}`}>
                {after.name}: {after.question}
              </Link>
            ) : (
              <Link href="/job-ad">The job ad, line by line</Link>
            )}
          </div>
        </nav>
      </main>
      <Bottom />
    </>
  );
}

export function Section({ title, children, id, wall = false }: { title: string; children: ReactNode; id?: string; wall?: boolean }) {
  return (
    <section className={wall ? 'wall' : 'wrap block'} id={id}>
      <div className={wall ? 'wrap stack' : 'stack'}>
        <h2>{title}</h2>
        {children}
      </div>
    </section>
  );
}

/** What the team can do with the answer. */
export function Memo({ to, items }: { to: string; items: ReactNode[] }) {
  return (
    <section className="wrap block">
      <div className="memo">
        <h2>What I would tell {to}</h2>
        <ol>
          {items.map((item, i) => (
            <li key={i}>
              <div>{item}</div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

export interface BriefRows {
  decision: string;
  measure: string;
  success: string;
  outside: string;
}

/** An example of what I would agree on with a team before opening the data. */
export function Brief({ rows, link }: { rows: BriefRows; link: string }) {
  return (
    <div className="stack">
      <h2>The brief</h2>
      <dl className="brief">
        <dt>The decision</dt>
        <dd>{rows.decision}</dd>
        <dt>We measure</dt>
        <dd>{rows.measure}</dd>
        <dt>It works if</dt>
        <dd>{rows.success}</dd>
        <dt>Left out on purpose</dt>
        <dd>{rows.outside}</dd>
      </dl>
      <p className="small soft">
        An example of what I would agree on with a team first. Here the team is imagined, and I wrote the brief together with the analysis. <a href={file(link)}>The full brief</a> has the definitions.
      </p>
    </div>
  );
}

export function Sure({ children }: { children: ReactNode }) {
  return (
    <div className="stack">
      <h2>How sure I am</h2>
      {children}
    </div>
  );
}

export function TwoSides({ children }: { children: ReactNode }) {
  return <section className="wrap block split even">{children}</section>;
}

/** Where a colleague finds the work itself. */
export function Workshop({ children, links }: { children: ReactNode; links: Array<[label: string, path: string]> }) {
  return (
    <section className="wrap block">
      <div className="split">
        <h2>For the colleague who has to maintain it</h2>
        <div className="stack">
          {children}
          <ul className="files">
            {links.map(([label, path]) => (
              <li key={path}>
                <a href={path.startsWith('http') || path.startsWith('/') ? path : file(path)}>{label}</a>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
