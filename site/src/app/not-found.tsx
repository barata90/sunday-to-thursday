import Link from '@/components/link';
import { Bottom, Top } from '@/components/chrome';
import { DAYS, SATURDAY } from '@/lib/week';

export default function NotFound() {
  return (
    <>
      <Top />
      <main id="main">
        <div className="flag">
          <div className="wrap page-top">
            <h1>This page is not in the calendar</h1>
            <p className="lead">The address may be old or mistyped. These six days exist.</p>
          </div>
        </div>
        <section className="wrap block last">
          <ul className="stack">
            {[...DAYS, SATURDAY].map((d) => (
              <li key={d.slug}>
                <Link href={`/${d.slug}`}>
                  {d.name}: {d.question}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      </main>
      <Bottom />
    </>
  );
}
