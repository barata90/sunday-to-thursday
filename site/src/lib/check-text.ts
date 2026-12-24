/** Holds every number in a text against the published ones. An assistant may write the memo. It may not invent a number. */
import { claims, type ClaimName } from './data.ts';

export type Verdict = 'published' | 'unknown' | 'skipped';

export interface Found {
  /** Position in the text */
  at: number;
  text: string;
  verdict: Verdict;
  /** The published number it agrees with. When there is none, a published amount that is within a tenth of it */
  claim?: ClaimName;
  why?: string;
}

type Unit = 'QAR' | '£' | '$' | '%' | '';

const NUMBER = /(QAR\s?|£|\$)?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?:\s?(billion|million|bn|m\b))?(\s?%|\s?percent|\s?per cent)?/gi;
const OF_A_HUNDRED = /^\s+(?:of|in|out of)\s+(?:every\s+)?100\b/i;
/** Fixed by the design of the analysis: fifty calls, ninety days, a year, and the 2,400 shares of a property in Qatar */
const SETTINGS = new Set([50, 90, 365, 2400]);
const MONTH = /^\s?(January|February|March|April|May|June|July|August|September|October|November|December)\b/i;
const UNITS: Record<string, Unit> = { qar: 'QAR', qar_m: 'QAR', qar_bn: 'QAR', gbp: '£', usd0: '$', usd2: '$', per100: '%', pct: '%', pct1: '%', pct_change: '%', pct_change1: '%' };

interface Known {
  name: ClaimName;
  value: number;
  unit: Unit;
}

const known: Known[] = (Object.keys(claims) as ClaimName[]).flatMap((name) => {
  const { value, form } = claims[name];
  if (typeof value !== 'number') return [];
  const unit = UNITS[form] ?? '';
  return [{ name, unit, value: unit === '%' ? 100 * Math.abs(value) : Math.abs(value) }];
});

export function checkText(text: string): Found[] {
  const found: Found[] = [];
  for (const match of text.matchAll(NUMBER)) {
    const [whole, currency = '', digits = '', decimals = '', scale = '', percent = ''] = match;
    const at = match.index;
    const before = text.slice(Math.max(0, at - 1), at);
    if (/[\w.]/.test(before)) continue; // part of a name or a code
    const shown = whole.trimEnd();
    const after = text.slice(at + whole.length);
    const unit = (percent || OF_A_HUNDRED.test(after) ? '%' : currency.trim().toUpperCase()) as Unit; // "8 of 100" says 8%
    const factor = /^b/i.test(scale) ? 1e9 : /^m/i.test(scale) ? 1e6 : 1;
    const value = Number(digits.replaceAll(',', '') + decimals) * factor;
    // Whoever writes 6.5 promises one decimal. Whoever writes 18 billion rounds to the billion.
    const room = 0.5 * factor * 10 ** -Math.max(0, decimals.length - 1);
    const same = known.filter((k) => k.unit === unit);
    const near = same.reduce<Known | undefined>((best, k) => (!best || Math.abs(k.value - value) < Math.abs(best.value - value) ? k : best), undefined);

    if (near && Math.abs(near.value - value) <= room * 1.0001 && (unit || value >= 11)) found.push({ at, text: shown, verdict: 'published', claim: near.name });
    else if (!unit && factor === 1 && MONTH.test(after)) found.push({ at, text: shown, verdict: 'skipped', why: 'a date' });
    else if (!unit && factor === 1 && !decimals && !digits.includes(',') && value >= 1900 && value <= 2100) found.push({ at, text: shown, verdict: 'skipped', why: 'a year' });
    else if (!unit && factor === 1 && !decimals && (value <= 10 || value === 100 || value === 1000)) found.push({ at, text: shown, verdict: 'skipped', why: 'a small count' });
    else if (!unit && factor === 1 && !decimals && SETTINGS.has(value)) found.push({ at, text: shown, verdict: 'skipped', why: 'a setting of the analysis' });
    else found.push({ at, text: shown, verdict: 'unknown', claim: near && unit !== '%' && Math.abs(near.value - value) <= 0.1 * Math.abs(value) ? near.name : undefined });
  }
  return found;
}
