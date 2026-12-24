import type { Metadata, Viewport } from 'next';
import localFont from 'next/font/local';
import type { ReactNode } from 'react';
import { Proofs } from '@/components/proof';
import { Tips } from '@/components/tips';
import { reloadOnce } from '@/lib/reload-once';
import './globals.css';

// One family drawn for both scripts, so Arabic and English on the same leaf look like one hand.
const readex = localFont({ src: '../../node_modules/@fontsource-variable/readex-pro/files/readex-pro-latin-wght-normal.woff2', weight: '160 700', variable: '--font-readex', display: 'swap' });
const readexArabic = localFont({ src: '../../node_modules/@fontsource-variable/readex-pro/files/readex-pro-arabic-wght-normal.woff2', weight: '160 700', variable: '--font-readex-arabic', display: 'swap' });

const address = process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : 'http://localhost:3000';
const description = 'Five teams, five questions, one working week in Doha. Every answer uses real data, and every number shows the query behind it. A work sample by Barata Amrin.';

export const metadata: Metadata = {
  metadataBase: new URL(address),
  title: { default: 'Sunday to Thursday: a working week of data science in Doha', template: '%s | Sunday to Thursday' },
  description,
  openGraph: { title: 'Sunday to Thursday', description, type: 'website', locale: 'en_GB' },
  twitter: { card: 'summary_large_image' },
  other: { commit: process.env.VERCEL_GIT_COMMIT_SHA ?? 'local' }, // lets a visitor, and the job that tests the public site, see which version this is
};

export const viewport: Viewport = { themeColor: '#8a1538' };

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${readex.variable} ${readexArabic.variable}`}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: reloadOnce }} />
      </head>
      <body>
        <a className="skip" href="#main">
          Skip to the content
        </a>
        <Proofs>{children}</Proofs>
        <Tips />
      </body>
    </html>
  );
}
