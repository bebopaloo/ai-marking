import { expect } from '@playwright/test';
import { classes, messy, NAME, open, test, title } from './app';

// Each screen with its title. A screen that still loads has another title, so the test waits for the real one.
const ROUTES: Record<string, string> = {
  'teacher/9T': 'Class 9T in all subjects',
  'teacher/9S': 'Class 9S in all subjects',
  'teacher/9T/geography': 'Geography, class 9T',
  'teacher/9S/french': 'French, class 9S',
  'teacher/9T/all/c01': 'Aisha Bello in all subjects',
  'teacher/9T/geography/c01': 'Aisha Bello in Geography',
  'teacher/9T/physics/c04': 'Ethan Obi in Physics',
  [`teacher/9T/geography/question/${NAME}/q3`]: 'Geography, homework 3, by question',
  [`teacher/9T/geography/c01/${NAME}/q3`]: 'Aisha Bello, Question 3',
  [`teacher/9T/geography/check/${NAME}/${messy.id}`]: `${messy.name}: too untidy to mark`,
  'teacher/9T/maths/check/maths-3': 'Ethan Obi, Question 4',
  [`teacher/9T/geography/release/${NAME}`]: 'Not ready to release',
  'pupil/c01': 'Aisha, here is your work in all your subjects',
  'pupil/c04': 'Ethan, here is your work in all your subjects',
  'pupil/c01/french': 'Aisha, here is your French feedback',
  'pupil/c04/physics': 'Ethan, here is your Physics feedback',
  'pupil/c13/french': `${classes['9S'].pupils[0]!.name.split(' ')[0]}, here is your French feedback`,
};
for (const width of [1360, 768, 375]) {
  test(`no screen scrolls sideways at ${width} px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    for (const [route, name] of Object.entries(ROUTES)) {
      await open(page, route);
      await expect(title(page), route).toHaveText(name);
      await page.waitForLoadState('networkidle');
      expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), route).toBeLessThanOrEqual(0);
      const empty = await page.locator('.paper').evaluateAll((all) => all.map((el) => el.clientHeight - [...el.children].reduce((n, c) => n + c.getBoundingClientRect().height, 0)));
      expect(empty.filter((n) => n > 1), `${route}: empty space below a page image`).toEqual([]);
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
