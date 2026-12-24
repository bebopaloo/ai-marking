import { readFileSync } from 'node:fs';
import { expect } from '@playwright/test';
import type { HardTest } from '../src/shared/types';
import { open, test } from './app';

const data = JSON.parse(readFileSync(new URL('../public/data/hard-test.json', import.meta.url), 'utf8')) as HardTest;
const groups = [...data.levels, ...data.kinds];
const missed = groups.reduce((n, g) => n + g.missed, 0);

test('the test screen opens from the top bar, and only then loads its data', async ({ page }) => {
  const loads: string[] = [];
  page.on('request', (r) => { if (r.url().endsWith('hard-test.json')) loads.push(r.url()); });
  await open(page, 'teacher');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  expect(loads).toEqual([]);
  await page.getByRole('link', { name: 'How well does it mark?' }).click();
  await expect(page.getByRole('heading', { level: 1, name: 'How well does it mark?' })).toBeVisible();
  await expect(page.getByText(`not noticed, out of ${groups.reduce((n, g) => n + g.total - g.returned, 0)} marked answers`)).toBeVisible();
  await expect(page.locator('.h-figure')).toHaveText(String(missed));
  for (const name of ['Teacher', 'Pupil']) await expect(page.getByRole('link', { name, exact: true })).toHaveAttribute('aria-current', 'false');
  for (const g of groups) await expect(page.getByRole('heading', { level: 3, name: new RegExp(`^${g.name}( \\d+ answers?)?$`) })).toBeVisible();
});

for (const width of [375, 1360]) {
  test(`the test screen does not scroll sideways at ${width} px, and its images load`, async ({ page }) => {
    await page.setViewportSize({ width, height: 812 });
    await open(page, 'test');
    await expect(page.getByRole('heading', { level: 2, name: 'Look at the mistakes' })).toBeVisible();
    // Open the table, so that the widest content is on the page.
    await page.getByText('Every number in a table').click();
    for (const image of await page.locator('.h-root img').all()) {
      await image.scrollIntoViewIfNeeded();
      await expect.poll(() => image.evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
    }
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
  });
}
