import { readFileSync } from 'node:fs';
import { expect, type Page, type Route, test } from '@playwright/test';

const json = (path: string) => JSON.parse(readFileSync(new URL(`../${path}`, import.meta.url), 'utf8'));
const claims: Record<string, { display: string; value: number; form: string }> = json('src/data/claims.json');
const definitions: Array<{ id: string; name: string }> = json('src/data/kpis.json');
const calls: Record<string, Array<{ customer_id: number }>> = json('public/data/calls.json');
const PAGES = ['/', '/sunday', '/monday', '/tuesday', '/wednesday', '/thursday', '/saturday', '/numbers', '/job-ad', '/report'];

/** Anything that a visitor should never see: errors, and requests to somebody else's server. */
function watch(page: Page): string[] {
  const problems: string[] = [];
  const home = new URL(test.info().project.use.baseURL!).host;
  page.on('console', (m) => m.type() === 'error' && problems.push(m.text()));
  page.on('pageerror', (e) => problems.push(e.message));
  page.on('request', (r) => {
    const url = new URL(r.url());
    if (url.protocol.startsWith('http') && url.host !== home) problems.push(`asks ${url.host}`);
  });
  return problems;
}

for (const path of PAGES)
  test(`${path} opens without errors, stays on its own server and fits the window @phone`, async ({ page }) => {
    const problems = watch(page);
    await page.goto(path, { waitUntil: 'load' });
    if (path === '/report') await page.waitForSelector('[data-visual-id]');
    await page.waitForTimeout(700);
    // A phone zooms out when a page is too wide, so the page is measured against the screen and not against the window.
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize()!.width);
    expect(problems).toEqual([]);
  });

test('the browser works out every published number', async ({ page }) => {
  await page.goto('/numbers');
  await page.getByRole('button', { name: /^Run all/ }).click();
  await expect(page.locator('#run-result')).toContainText(`All ${Object.keys(claims).length} are the same`, { timeout: 100_000 });
});

test('a number opens its query, and a changed query gives another answer', async ({ page }) => {
  await page.goto('/thursday');
  await page.locator('button.n', { hasText: claims.missing_weeks!.display }).first().click();
  const drawer = page.getByRole('dialog');
  await expect(drawer).toContainText('CLEAN.REGISTER_WEEKS');
  await drawer.getByRole('button', { name: 'Run it in my browser' }).click();
  await expect(drawer).toContainText('Your browser worked out the same number', { timeout: 60_000 });
  await drawer.getByRole('button', { name: 'For your browser' }).click();
  await drawer.getByRole('textbox').fill('SELECT 6 * 7 AS answer');
  await drawer.getByRole('button', { name: 'Run it in my browser' }).click();
  await expect(drawer.locator('tbody')).toHaveText('42');
});

test('the live report shows the published key figures', async ({ page }) => {
  await page.goto('/report');
  await page.getByRole('tab', { name: /^All key figures/ }).click();
  for (const { id } of definitions) {
    const card = page.locator(`[data-visual-id="k_${id}"]`);
    await expect(card).toHaveAttribute('data-status', 'ready', { timeout: 30_000 });
    const { value, form } = claims[id]!;
    let shown = '';
    await expect
      .poll(async () => (shown = (await card.innerText()).split('\n').find((line) => /^(QAR\s|£|\$)?-?[\d,.]+(%|B|M)?$/.test(line.trim())) ?? ''), { message: `${id} shows a number`, timeout: 30_000 })
      .not.toBe('');
    const scale = shown.endsWith('B') ? 1e9 : shown.endsWith('M') ? 1e6 : /^p/.test(form) ? 0.01 : 1;
    const digits = /\.(\d+)/.exec(shown)?.[1]?.length ?? 0;
    const number = Number(shown.replace(/[^\d.-]/g, '')) * scale;
    expect(Math.abs(number - value), `${id} shows ${shown}, published is ${value}`).toBeLessThanOrEqual(0.5001 * scale * 10 ** -digits);
  }
});

test('files that fail to load once do not leave a hole in the page', async ({ page }) => {
  // Every script, style sheet and data file is refused the first time.
  const asked = new Map<string, number>();
  await page.route(/\.(js|css|json|wasm|arrow)(\.gz)?$/, async (route) => {
    const { pathname } = new URL(route.request().url());
    asked.set(pathname, (asked.get(pathname) ?? 0) + 1);
    await (asked.get(pathname) === 1 ? route.fulfill({ status: 403, body: 'refused' }) : route.fallback());
  });
  await page.goto('/report');
  await expect(page.locator('canvas').first()).toBeVisible({ timeout: 60_000 });
  await expect(page.getByTestId('visual-boundary')).toHaveCount(0);
  await page.goto('/sunday');
  await expect(async () => {
    await page.locator('button.n').first().click();
    await expect(page.getByRole('dialog')).toBeVisible({ timeout: 1000 });
  }).toPass();
  await page.getByRole('dialog').getByRole('button', { name: 'Run it in my browser' }).click();
  await expect(page.getByRole('dialog')).toContainText('Your browser worked out the same number', { timeout: 60_000 });
  expect([...asked.values()].filter((times) => times > 1).length).toBeGreaterThan(15);
});

test('the pipeline refuses a broken file and says why', async ({ page }) => {
  await page.goto('/saturday');
  await page.getByLabel('A column gets another name').check();
  await expect(page.locator('.mail')).toContainText('The run stops');
  await expect(page.locator('.mail')).toContainText('property_value');
  await page.getByLabel('Two columns change places').check();
  await expect(page.locator('.mail')).toContainText('The run goes on');
});

test('the draft checker names invented numbers', async ({ page }) => {
  await page.goto('/saturday#draft');
  const draft = page.getByLabel('Draft');
  await draft.fill(`Land rose by ${claims.land_2026_on_2024!.display}. Sales doubled to QAR 77 billion.`);
  await expect(page.locator('.checked mark.published')).toHaveText(claims.land_2026_on_2024!.display);
  await expect(page.locator('.checked mark.unknown')).toHaveText('QAR 77 billion');
});

test('the list for your own orders finds the same fifty customers as the pipeline', async ({ page }) => {
  await page.goto('/sunday');
  const tool = page.locator('.tool', { has: page.getByRole('heading', { name: 'Now with your own orders' }) });
  await tool.getByRole('button', { name: /wholesaler/ }).click();
  await expect(tool.locator('tbody tr')).toHaveCount(50, { timeout: 60_000 });
  const found = await tool.locator('tbody tr').evaluateAll((rows) => rows.map((r) => r.textContent!));
  const last = Object.keys(calls).sort().at(-1)!;
  for (const [i, { customer_id }] of calls[last]!.entries()) expect(found[i]).toContain(String(customer_id));
});

test('a file of your own is read inside the page', async ({ page }) => {
  const problems = watch(page);
  const lines = ['client,order date,total'];
  // Three regular customers. The first one has been silent for much longer than usual.
  for (let i = 0; i < 12; i++) lines.push(`Al Noor,${String(1 + i).padStart(2, '0')}/01/2026,500`);
  for (let m = 1; m <= 9; m++) for (const d of ['03', '17']) lines.push(`Barwa Shop,${d}/${String(m).padStart(2, '0')}/2026,300`, `Corniche,${d}/${String(m).padStart(2, '0')}/2026,"1,200"`);
  await page.goto('/sunday');
  const tool = page.locator('.tool', { has: page.getByRole('heading', { name: 'Now with your own orders' }) });
  await tool.locator('input[type=file]').setInputFiles({ name: 'orders.csv', mimeType: 'text/csv', buffer: Buffer.from(lines.join('\n')) });
  await tool.getByRole('button', { name: /^Make/ }).click({ timeout: 60_000 });
  await expect(tool.locator('tbody tr').first()).toContainText('Al Noor', { timeout: 60_000 });
  await expect(tool).toContainText('48 of 48 lines used');
  expect(problems).toEqual([]);
});

test('an assistant can list the tools and use them', async ({ request }) => {
  const ask = async (method: string, params: object) => {
    const response = await request.post('/api/mcp', {
      headers: { accept: 'application/json, text/event-stream', 'content-type': 'application/json' },
      data: { jsonrpc: '2.0', id: 1, method, params },
    });
    expect(response.ok()).toBe(true);
    const text = await response.text();
    const line = text.startsWith('{') ? text : text.split('\n').find((l) => l.startsWith('data: '))!.slice(6);
    return JSON.parse(line).result;
  };
  const { tools } = await ask('tools/list', {});
  expect(tools.map((t: { name: string }) => t.name).sort()).toEqual(['call_list', 'check_text', 'fair_price', 'get_number', 'list_numbers', 'plan_counters', 'read_ab_test']);
  const answer = await ask('tools/call', { name: 'get_number', arguments: { name: 'never_paid' } });
  expect(answer.structuredContent.value).toBe(claims.never_paid!.display);
  const refused = await ask('tools/call', { name: 'fair_price', arguments: { district: 'Atlantis', area_m2: 500 } });
  expect(refused.isError).toBe(true);
});

test('every link on the site leads somewhere', async ({ page, request }) => {
  const links = new Set<string>();
  for (const path of PAGES.filter((p) => p !== '/report')) {
    await page.goto(path);
    for (const href of await page.locator('a[href^="/"]').evaluateAll((all) => all.map((a) => a.getAttribute('href')!.split('#')[0]!))) if (href) links.add(href);
  }
  for (const href of links) expect((await request.get(href)).status(), href).toBe(200);
  expect((await request.get('/no-such-page')).status()).toBe(404);
});
