// Prints the board paper to public/thursday-board-paper.pdf. Run it after `npm run build`: npm run paper
import { spawn } from 'node:child_process';
import { chromium } from '@playwright/test';

const port = 3101;
const server = spawn('npx', ['next', 'start', '-p', String(port)], { detached: true, stdio: 'ignore' });
try {
  const address = `http://localhost:${port}/board-paper`;
  for (let i = 0; i < 60 && !(await fetch(address).catch(() => null)); i++) await new Promise((done) => setTimeout(done, 500));
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(address, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: 'public/thursday-board-paper.pdf', preferCSSPageSize: true, printBackground: true });
  await browser.close();
} finally {
  process.kill(-server.pid);
}
