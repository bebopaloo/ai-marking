import { expect } from '@playwright/test';
import { messy, NAME, open, test, title } from './app';

const ROUTES = [
  'teacher/9T', 'teacher/9S', 'teacher/9T/geography', 'teacher/9S/french', 'teacher/9T/all/c01', 'teacher/9T/geography/c01', 'teacher/9T/physics/c04',
  `teacher/9T/geography/question/${NAME}/q3`, `teacher/9T/geography/c01/${NAME}/q3`, `teacher/9T/geography/check/${NAME}/${messy.id}`,
  'teacher/9T/maths/check/maths-3', `teacher/9T/geography/release/${NAME}`, 'pupil/c01', 'pupil/c04', 'pupil/c01/french', 'pupil/c04/physics', 'pupil/c13/french',
];
for (const width of [1360, 768, 375]) {
  test(`no screen scrolls sideways at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    for (const route of ROUTES) {
      await open(page, route);
      await expect(title(page)).toBeVisible();
      await page.waitForLoadState('networkidle');
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), { message: route }).toBeLessThanOrEqual(0);
    }
  });
}

test('the ring stays inside the page image', async ({ page }) => {
  await open(page, 'pupil/c01/geography/geography-2/q1');
  const image = page.getByRole('region', { name: 'My page' }).locator('img');
  await expect.poll(() => image.evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
  // Measure both in one step: the page can move while the fonts load.
  const [outer, ring] = await image.evaluate((el) => [el, el.parentElement!.querySelector('[data-testid="error-ring"]')!].map((e) => { const b = e.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom }; }));
  expect(ring!.r - ring!.l).toBeGreaterThan(0);
  expect(ring!.l).toBeGreaterThanOrEqual(outer!.l - 0.5);
  expect(ring!.t).toBeGreaterThanOrEqual(outer!.t - 0.5);
  expect(ring!.r).toBeLessThanOrEqual(outer!.r + 0.5);
  expect(ring!.b).toBeLessThanOrEqual(outer!.b + 0.5);
});
