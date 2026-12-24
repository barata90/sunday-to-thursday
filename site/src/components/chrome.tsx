import Link from '@/components/link';
import { DAYS, GITHUB, LINKEDIN, REPO, SATURDAY } from '@/lib/week';

const PAGES = [...[...DAYS, SATURDAY].map((d) => ({ href: `/${d.slug}`, label: d.name })), { href: '/report', label: 'Live report' }, { href: '/job-ad', label: 'The job ad' }];

export function Top({ here }: { here?: string }) {
  return (
    <header className="wrap bar">
      <Link className="home" href="/">
        Sunday to Thursday
      </Link>
      <nav aria-label="Pages">
        <ul>
          {PAGES.map((p) => (
            <li key={p.href}>
              {p.href === '/report' ? (
                <a href={p.href}>{p.label}</a>
              ) : (
                <Link href={p.href} aria-current={here === p.href ? 'page' : undefined}>
                  {p.label}
                </Link>
              )}
            </li>
          ))}
        </ul>
      </nav>
    </header>
  );
}

export function Bottom() {
  return (
    <footer>
      <div className="wrap split even">
        <p>
          <strong>Barata Amrin</strong>, statistician. <a href={LINKEDIN}>LinkedIn</a>, <a href={GITHUB}>GitHub</a>, <a href={REPO}>the code of this site</a>, <Link href="/numbers">every number with its query</Link>.
        </p>
        <p className="soft">
          Data: Ministry of Justice and Ministry of Interior of Qatar (CC BY 4.0), Online Retail II by Daqing Chen (CC BY 4.0), geoBoundaries (CC BY 4.0) and the email test of Kevin Hillstrom. This is a work sample. None of these organisations has
          checked or endorsed it, and it is not advice to buy or sell property.
        </p>
      </div>
    </footer>
  );
}
