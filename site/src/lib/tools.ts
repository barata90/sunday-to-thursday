import { z } from 'zod';
import callsFile from '../../public/data/calls.json' with { type: 'json' };
import pricesFile from '../../public/data/prices.json' with { type: 'json' };
import { checkText } from './check-text.ts';
import { type Call, claims, type ClaimName, wednesday } from './data.ts';
import { type Deal, fairPrice, type Kind } from './price.ts';
import { averageWait, countersNeeded } from './queue.ts';
import { read } from './test.ts';

/** What an AI assistant can ask this site. One tool for each day, and three that keep the numbers honest. Nothing here can write. */

const calls = callsFile as unknown as Record<string, Call[]>;
const prices = pricesFile as unknown as { day_zero: string; today: number; kinds: Kind[]; districts: Record<string, { municipality: string; deals: Record<string, Deal[]> }> };
const sundays = Object.keys(calls).sort();
const SECTIONS = [...new Set(Object.values(claims).map((c) => c.section))];

export class NotFound extends Error {}

const whole = (v: number) => Math.round(v);
const dayOf = (day: number) => new Date(Date.parse(prices.day_zero) + 864e5 * day).toISOString().slice(0, 10);
const people = z.number().int().min(1).max(1e9);

export const tools = {
  list_numbers: {
    title: 'List the published numbers',
    description: 'All numbers published on the site, in words, with the name to use in get_number. Call this first, and quote numbers from here instead of estimating them.',
    input: z.object({ day: z.string().optional().describe(`One of: ${SECTIONS.join(', ')}. Leave it out for all of them.`) }),
    run: ({ day }: { day?: string }) => {
      const wanted = day?.trim().toLowerCase();
      const rows = Object.entries(claims).filter(([, c]) => !wanted || c.section.toLowerCase() === wanted);
      if (!rows.length) throw new NotFound(`There is no part called "${day}". Use one of: ${SECTIONS.join(', ')}.`);
      return { numbers: rows.map(([name, c]) => ({ name, value: c.display, meaning: c.label, day: c.section })) };
    },
  },
  get_number: {
    title: 'Get one number with its query',
    description: 'One published number, what it means, and the SQL that produced it.',
    input: z.object({ name: z.string().describe('A name from list_numbers, for example land_2026_on_2024') }),
    run: ({ name }: { name: string }) => {
      const claim = claims[name.trim() as ClaimName];
      if (!claim) throw new NotFound(`There is no number called "${name}". Call list_numbers to see them all.`);
      return { name, value: claim.display, exact: claim.value, meaning: claim.label, sql: claim.snowflake };
    },
  },
  call_list: {
    title: 'Sunday: whom to call',
    description: `The call list of the wholesaler for one Sunday, with what happened in the 90 days after it. There are ${sundays.length} Sundays between ${sundays[0]} and ${sundays.at(-1)}.`,
    input: z.object({
      sunday: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'Use the form YYYY-MM-DD').default('2011-09-04'),
      limit: z.number().int().min(1).max(50).default(10),
    }),
    run: ({ sunday = '2011-09-04', limit = 10 }: { sunday?: string; limit?: number }) => {
      const list = calls[sunday];
      if (!list) throw new NotFound(`There is no list for ${sunday}. Sundays with a list: ${sundays.join(', ')}.`);
      return {
        sunday,
        stopped_of_all_on_the_list: `${list.filter((c) => c.stopped).length} of ${list.length}`,
        calls: list.slice(0, limit).map((c) => ({
          rank: c.rank,
          customer: c.customer_id,
          orders_in_a_year: c.orders,
          usual_days_between_orders: whole(c.usual_gap),
          days_of_silence: c.silence,
          usual_90_day_sales_gbp: whole(c.usual_90),
          chance_of_stopping: Number(c.chance.toFixed(2)),
          start_with: c.favourite,
          ordered_nothing_in_the_next_90_days: Boolean(c.stopped),
        })),
      };
    },
  },
  read_ab_test: {
    title: 'Monday: read an A/B test',
    description: 'Reads a test with two groups. Gives the difference with its 95% range, the p-value, and a warning when the groups were not split as planned.',
    input: z.object({ a_people: people, a_buyers: z.number().int().min(0), b_people: people, b_buyers: z.number().int().min(0) }),
    run: (t: { a_people: number; a_buyers: number; b_people: number; b_buyers: number }) => {
      if (t.a_buyers > t.a_people || t.b_buyers > t.b_people) throw new NotFound('A group cannot have more buyers than people.');
      const r = read({ people: t.a_people, buyers: t.a_buyers }, { people: t.b_people, buyers: t.b_buyers });
      const points = (v: number) => Number((100 * v).toFixed(3));
      return {
        rate_a_percent: points(r.rateA),
        rate_b_percent: points(r.rateB),
        difference_in_points: points(r.change),
        range_95: [points(r.low), points(r.high)],
        p_value: Number(r.p.toPrecision(3)),
        reading: r.splitP < 0.001 ? 'The groups are more uneven than chance allows. Find out why before reading the result.' : r.low > 0 ? 'B is better.' : r.high < 0 ? 'A is better.' : 'The test cannot tell the two apart.',
      };
    },
  },
  fair_price: {
    title: 'Tuesday: a fair price in Qatar',
    description: 'A price per square metre for land, a house or a building in one district, with a range that held for about 80 of 100 land and house sales it had never seen. Based on sales registered up to 26 November 2026. This is not a valuation.',
    input: z.object({
      district: z.string().describe('For example Al Wukair, Lusail 69 or Al Sakhama'),
      kind: z.enum(['Land', 'House', 'Building']).default('Land'),
      area_m2: z.number().min(80).max(20000),
    }),
    run: ({ district, kind = 'Land', area_m2 }: { district: string; kind?: string; area_m2: number }) => {
      const names = Object.keys(prices.districts);
      const wanted = district.trim().toLowerCase();
      const name = names.find((n) => n.toLowerCase() === wanted);
      if (!name) {
        const near = names.filter((n) => wanted.split(/\s+/).some((w) => w.length > 2 && n.toLowerCase().includes(w))).slice(0, 8);
        throw new NotFound(`There is no district called "${district}" with enough sales. ${near.length ? `Did you mean ${near.join(', ')}?` : `Examples: ${names.slice(0, 8).join(', ')}.`}`);
      }
      const place = prices.districts[name]!;
      const deals = place.deals[kind];
      const settings = prices.kinds.find((k) => k.kind === kind)!;
      if (!deals) throw new NotFound(`Too few sales of this kind in ${name}. It has: ${Object.keys(place.deals).join(', ')}.`);
      const fair = fairPrice(deals, settings, area_m2, prices.today);
      return {
        district: name,
        municipality: place.municipality,
        kind,
        area_m2,
        qar_per_m2: whole(fair.perM2),
        price_qar: whole(fair.perM2 * area_m2),
        range_qar: [whole(fair.low * area_m2), whole(fair.high * area_m2)],
        range_held_for: `${whole(100 * settings.inside)} of 100 sales of this kind in the test year`,
        most_similar_sales: fair.deals.slice(0, 5).map((d) => ({ registered: dayOf(d.day), area_m2: d.area, qar_per_m2: whole(d.price), share_of_weight_percent: whole(100 * d.weight) })),
      };
    },
  },
  plan_counters: {
    title: 'Wednesday: counters for Ramadan 2027',
    description: `How many counters a service centre needs in each week around Ramadan 2027, from the rhythm of ${wednesday.ramadans} Ramadans of driving licences in Qatar.`,
    input: z.object({
      visitors_on_a_normal_day: z.number().min(1).max(20000),
      minutes_per_visitor: z.number().min(1).max(120).default(8),
      normal_hours_open: z.number().min(1).max(24).default(7),
      ramadan_hours_open: z.number().min(1).max(24).default(5),
      acceptable_wait_minutes: z.number().min(1).max(120).default(10),
    }),
    run: (p: { visitors_on_a_normal_day: number; minutes_per_visitor?: number; normal_hours_open?: number; ramadan_hours_open?: number; acceptable_wait_minutes?: number }) => {
      const { visitors_on_a_normal_day: visitors, minutes_per_visitor: minutes = 8, normal_hours_open: normal = 7, ramadan_hours_open: ramadan = 5, acceptable_wait_minutes: wait = 10 } = p;
      return {
        counters_on_a_normal_day: countersNeeded(visitors / normal, minutes, wait),
        weeks: wednesday.weeks.map((w) => {
          const perHour = (visitors * w.load) / (w.week.startsWith('Ramadan') ? ramadan : normal);
          const counters = countersNeeded(perHour, minutes, wait);
          return { week: w.week, from: w.first_day, to: w.last_day, share_of_a_normal_day: Number(w.load.toFixed(3)), visitors_per_hour: Number(perHour.toFixed(1)), counters, average_wait_minutes: Number(averageWait(perHour, minutes, counters).toFixed(1)) };
        }),
      };
    },
  },
  check_text: {
    title: 'Thursday: check the numbers in a draft',
    description: 'Holds every number in a text against the published ones, and names those that no query supports. Use it on your own draft before you show it to anybody.',
    input: z.object({ text: z.string().min(1).max(20000) }),
    run: ({ text }: { text: string }) => {
      const found = checkText(text);
      const describe = (name?: ClaimName) => (name ? { name, published: claims[name].display, meaning: claims[name].label } : undefined);
      return {
        supported: found.filter((f) => f.verdict === 'published').map((f) => ({ in_text: f.text, ...describe(f.claim) })),
        not_supported: found.filter((f) => f.verdict === 'unknown').map((f) => ({ in_text: f.text, closest: describe(f.claim) })),
        not_checked: found.filter((f) => f.verdict === 'skipped').map((f) => ({ in_text: f.text, because: f.why })),
        note: 'A number can be right and still stand in the wrong sentence. Read the meaning as well.',
      };
    },
  },
} as const;

export type ToolName = keyof typeof tools;

/** Validates the arguments and runs the tool. A question without an answer comes back as text, not as a crash. */
export function call(name: ToolName, args: unknown): { ok: true; data: unknown } | { ok: false; message: string } {
  const tool = tools[name];
  const parsed = tool.input.safeParse(args ?? {});
  if (!parsed.success) return { ok: false, message: parsed.error.issues.map((i) => `${i.path.join('.') || 'input'}: ${i.message}`).join('; ') };
  try {
    return { ok: true, data: (tool.run as (a: unknown) => unknown)(parsed.data) };
  } catch (error) {
    if (error instanceof NotFound) return { ok: false, message: error.message };
    throw error;
  }
}
