import assert from 'node:assert/strict';
import { test } from 'node:test';
import { claims } from '../src/lib/data.ts';
import { call } from '../src/lib/tools.ts';

const ok = (result: ReturnType<typeof call>) => {
  assert.ok(result.ok, result.ok ? '' : result.message);
  return result.data as Record<string, any>;
};

test('all numbers are listed in words', () => {
  const { numbers } = ok(call('list_numbers', {}));
  assert.equal(numbers.length, Object.keys(claims).length);
  for (const n of numbers) assert.ok(n.meaning.length > 8 && n.value, n.name);
  assert.ok(ok(call('list_numbers', { day: 'monday' })).numbers.every((n: { day: string }) => n.day === 'Monday'));
});

test('a number comes with its query', () => {
  const n = ok(call('get_number', { name: 'land_2026_on_2024' }));
  assert.equal(n.value, claims.land_2026_on_2024.display);
  assert.match(n.sql, /MART\.LAND_COMPARED/);
});

test('the call list has fifty customers and says how it ended', () => {
  const list = ok(call('call_list', { sunday: '2011-09-04', limit: 50 }));
  assert.equal(list.calls.length, 50);
  const stopped = list.calls.filter((c: Record<string, unknown>) => c.ordered_nothing_in_the_next_90_days).length;
  assert.equal(list.stopped_of_all_on_the_list, `${stopped} of 50`);
});

test('the price tool answers with a range around the price', () => {
  const fair = ok(call('fair_price', { district: 'al wukair', kind: 'Land', area_m2: 600 }));
  const [low, high] = fair.range_qar;
  assert.ok(low < fair.price_qar && fair.price_qar < high);
  assert.equal(fair.most_similar_sales.length, 5);
});

test('the A/B tool calls a clear winner, and stays silent when there is none', () => {
  assert.equal(ok(call('read_ab_test', { a_people: 10000, a_buyers: 500, b_people: 10000, b_buyers: 650 })).reading, 'B is better.');
  assert.equal(ok(call('read_ab_test', { a_people: 1000, a_buyers: 50, b_people: 1000, b_buyers: 55 })).reading, 'The test cannot tell the two apart.');
  assert.match(ok(call('read_ab_test', { a_people: 10000, a_buyers: 500, b_people: 8000, b_buyers: 400 })).reading, /more uneven than chance/);
});

test('Ramadan needs more counters than its visitors suggest', () => {
  const plan = ok(call('plan_counters', { visitors_on_a_normal_day: 600 }));
  const first = plan.weeks.find((w: { week: string }) => w.week === 'Ramadan week 1');
  assert.ok(first.share_of_a_normal_day < 1);
  assert.ok(first.counters >= plan.counters_on_a_normal_day);
});

test('questions without an answer come back as sentences', () => {
  for (const [name, args] of [
    ['get_number', { name: 'nothing' }],
    ['call_list', { sunday: '2011-09-05' }],
    ['call_list', { sunday: 'last week' }],
    ['fair_price', { district: 'Atlantis', area_m2: 500 }],
    ['fair_price', { district: 'Al Wukair', area_m2: 5 }],
    ['read_ab_test', { a_people: 10, a_buyers: 20, b_people: 10, b_buyers: 1 }],
  ] as const) {
    const result = call(name, args);
    assert.ok(!result.ok && result.message.length > 20, name);
  }
});
