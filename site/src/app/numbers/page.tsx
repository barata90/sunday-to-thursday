import type { Metadata } from 'next';
import { Bottom, Top } from '@/components/chrome';
import { RunAll } from '@/components/run-all';
import { claims } from '@/lib/data';
import { file } from '@/lib/week';

const title = 'Every number, with its query';
const description = 'All published numbers of the week. Press one to read its SQL, or let your own browser work out every one of them.';
export const metadata: Metadata = { title, description, openGraph: { title, description } };

export default function Page() {
  return (
    <>
      <Top here="/numbers" />
      <main id="main">
        <div className="flag">
          <div className="wrap page-top">
            <h1>Every number, with its query</h1>
            <p className="lead">
              This site underlines {Object.keys(claims).length} numbers. Each is the answer to one query in <a href={file('sql/claims.sql')}>claims.sql</a>. Press a number to read its SQL, change it and run it.
            </p>
          </div>
        </div>
        <div className="wrap block last">
          <RunAll />
        </div>
      </main>
      <Bottom />
    </>
  );
}
