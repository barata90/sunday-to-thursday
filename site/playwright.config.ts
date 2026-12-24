import { defineConfig, devices } from '@playwright/test';

/** Opens the finished site in a browser. SITE=https://... tests a published one instead of a local build, one page at a time. */
const address = process.env.SITE ?? 'http://localhost:3100';

export default defineConfig({
  testDir: 'tests',
  testMatch: '*.spec.ts',
  timeout: 120_000,
  retries: process.env.CI ? 1 : 0,
  workers: process.env.SITE ? 1 : 2,
  reporter: process.env.CI ? [['github'], ['list']] : 'list',
  use: { baseURL: address, trace: 'retain-on-failure' },
  projects: [
    { name: 'computer', use: { ...devices['Desktop Chrome'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] }, grep: /@phone/ },
  ],
  webServer: process.env.SITE ? undefined : { command: 'npx next start -p 3100', url: address, reuseExistingServer: false, timeout: 60_000 },
});
