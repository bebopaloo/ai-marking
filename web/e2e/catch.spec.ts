import { readFileSync } from 'node:fs';
import { expect } from '@playwright/test';
import type { VerifyTest } from '../src/shared/types';
import { open, test } from './app';

const data = JSON.parse(readFileSync(new URL('../public/data/verify.json', import.meta.url), 'utf8')) as VerifyTest;

for (const width of [375, 1360]) {
  test(`a reader can do the whole exercise at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 812 });
    await open(page, 'teacher');
    await page.getByRole('link', { name: 'Catch the AI' }).click();
    for (const [i, item] of data.items.entries()) {
      await expect(page.getByRole('heading', { name: `Answer ${i + 1} of ${data.items.length}` })).toBeVisible();
      const image = page.locator('.h-shot img');
      await expect(image).toHaveAttribute('src', `./data/${item.crop}`);
      await expect.poll(() => image.evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
      const right = item.fair_marks.includes(item.marks);
      await page.getByRole('button', { name: `The mark is ${right ? 'right' : 'wrong'}` }).click();
      await expect(page.getByRole('status')).toContainText('Yes.');
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
      await page.getByRole('button', { name: i + 1 < data.items.length ? 'Next answer' : 'See your result' }).click();
    }
    await expect(page.getByText(`You were correct on ${data.items.length} of ${data.items.length}.`)).toBeVisible();
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
    await page.getByRole('link', { name: 'See the full test' }).click();
    const found = data.plants.reduce((n, p) => n + p.found, 0);
    await expect(page.getByRole('heading', { name: `Planted mistakes that it found: ${found}` })).toBeVisible();
    await expect(page.getByRole('heading', { name: `Real mistakes that it found: ${data.real_found} of ${data.real_misses}` })).toBeVisible();
  });
}
