import { expect, type Page } from '@playwright/test';
import { flagged, messy, open, results, reviewAndRelease, sample, test } from './app';

const noSidewaysScroll = async (page: Page, route: string) => {
  await open(page, route);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), { message: route }).toBeLessThanOrEqual(0);
};

test('no main screen scrolls sideways on a narrow phone', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  const a = flagged[0] ?? sample[0] ?? results.answers[0]!;
  const id = results.pupils[0]!.pupil.id;
  for (const route of ['teacher', `teacher/review/${a.pupil_id}/${a.question_id}`, `teacher/answer/${a.pupil_id}/${a.question_id}`, 'teacher/questions', 'teacher/pupils', 'teacher/release', `pupil/${id}/homework`, ...messy.map((p) => `teacher/hand-back/${p.id}`)]) {
    await noSidewaysScroll(page, route);
  }
  await reviewAndRelease(page);
  for (const route of ['teacher/release', `pupil/${id}/homework`, `pupil/${id}/plans`, ...messy.map((p) => `pupil/${p.id}/homework`)]) await noSidewaysScroll(page, route);
});

// Prefer an answer with a ring, so that the test covers the image and the ring together.
// A messy paper has its own screen, with no ring.
const marked = results.answers.filter((a) => a.crop && !messy.some((p) => p.id === a.pupil_id));
const cropped = marked.find((a) => a.error_line && a.line_boxes[a.error_line - 1]) ?? marked[0];

for (const width of [1360, 375]) {
  test(`a page image loads and its ring stays inside it at ${width} px`, async ({ page }) => {
    test.skip(!cropped, 'no answer has an image');
    const a = cropped!;
    await page.setViewportSize({ width, height: 900 });
    await open(page, `teacher/answer/${a.pupil_id}/${a.question_id}`);
    const image = page.getByRole('region', { name: "Pupil's page" }).locator('img');
    await expect.poll(() => image.evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
    if (!a.error_line || !a.line_boxes[a.error_line - 1]) return;
    // Measure both in one step: the page can move between two steps while the fonts load.
    const { outer, ring } = await image.evaluate((el) => {
      const box = (e: Element) => { const { x, y, width, height } = e.getBoundingClientRect(); return { x, y, width, height }; };
      return { outer: box(el), ring: box(el.parentElement!.querySelector('[data-testid="error-ring"]')!) };
    });
    expect(ring.width).toBeGreaterThan(0);
    expect(ring.height).toBeGreaterThan(0);
    expect(ring.x).toBeGreaterThanOrEqual(outer.x - 0.5);
    expect(ring.y).toBeGreaterThanOrEqual(outer.y - 0.5);
    expect(ring.x + ring.width).toBeLessThanOrEqual(outer.x + outer.width + 0.5);
    expect(ring.y + ring.height).toBeLessThanOrEqual(outer.y + outer.height + 0.5);
  });
}
