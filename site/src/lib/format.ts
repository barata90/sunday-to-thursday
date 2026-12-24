const number = (digits: number) => new Intl.NumberFormat('en-GB', { maximumFractionDigits: digits, minimumFractionDigits: digits });

export const int = (v: number) => number(0).format(v);
export const dec = (v: number, digits = 1) => number(digits).format(v);
export const pct = (v: number, digits = 0) => `${number(digits).format(100 * v)}%`;
export const gbp = (v: number) => `£${int(v)}`;
export const usd = (v: number, digits = 2) => `${v < 0 ? '-' : ''}$${number(digits).format(Math.abs(v))}`;
export const signedUsd = (v: number) => `${v < 0 ? 'minus ' : 'plus '}$${number(2).format(Math.abs(v))}`;

/** QAR 2.45 million, QAR 850,000 */
export const qar = (v: number) => (Math.abs(v) >= 1e9 ? `QAR ${number(1).format(v / 1e9)} billion` : Math.abs(v) >= 1e6 ? `QAR ${number(2).format(v / 1e6)} million` : `QAR ${int(v)}`);

const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/** 2026-12-24 becomes 24 December 2026, or 24 Dec with short. Dates here have no time zone. */
export function date(iso: string, style: 'long' | 'short' | 'month' = 'long'): string {
  const [y, m, d] = iso.split('-').map(Number) as [number, number, number];
  const name = months[m - 1]!;
  if (style === 'short') return `${d} ${name.slice(0, 3)}`;
  if (style === 'month') return `${name.slice(0, 3)} ${y}`;
  return `${d} ${name} ${y}`;
}

export const addDays = (iso: string, days: number): string => {
  const at = new Date(`${iso}T00:00:00Z`);
  at.setUTCDate(at.getUTCDate() + days);
  return at.toISOString().slice(0, 10);
};

/** GIFT CARD HOLDER becomes Gift card holder */
export const sentence = (text: string) => text.charAt(0).toUpperCase() + text.slice(1).toLowerCase();
