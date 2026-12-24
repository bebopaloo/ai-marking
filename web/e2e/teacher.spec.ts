import { expect } from '@playwright/test';
import { decide, extra, flagged, open, otherMark, pupil, release, releaseClass, results, sample, test, total } from './app';

const first = (flagged[0] ?? sample[0] ?? results.answers[0]!).pupil_id;

test('the teacher decides, checks the sample and releases, and only then the pupil sees marks', async ({ page }) => {
  await open(page, `pupil/${first}/homework`);
  await expect(page.getByRole('heading', { name: /is still checking/ })).toBeVisible();
  await expect(page.getByRole('region', { name: 'My feedback' })).toHaveCount(0);
  await expect(page.getByText(`out of`)).toHaveCount(0);

  for (const a of [...flagged, ...sample]) await decide(page, a);
  await open(page, `pupil/${first}/homework`);
  await expect(page.getByRole('heading', { name: /is still checking/ })).toBeVisible();

  await releaseClass(page);
  await open(page, `pupil/${first}/homework`);
  await expect(page.locator('.pupil-total')).toContainText(String(total(first)));
  await expect(page.getByRole('region', { name: 'My feedback' })).toBeVisible();
  await expect(page.getByRole('heading', { level: 1 })).toContainText(pupil(first).name.split(' ')[0]!);
});

test('a changed sample mark adds checks and blocks the release until they are done', async ({ page }) => {
  test.skip(sample.length === 0 || extra.length === 0, 'the results file has no sample or no extra sample');
  for (const a of flagged) await decide(page, a);
  const [changed, ...rest] = sample;
  await decide(page, changed!, otherMark(changed!));
  for (const a of rest) await decide(page, a);

  await open(page, 'teacher/release');
  await expect(page.getByRole('heading', { name: 'Not ready to release' })).toBeVisible();
  await expect(page.getByRole('button', { name: release })).toHaveCount(0);

  for (const a of extra) await decide(page, a);
  await releaseClass(page);
});

test('a reload keeps the session, and "Start the demo again" clears it', async ({ page }) => {
  for (const a of [...flagged, ...sample]) await decide(page, a);
  await releaseClass(page);
  await page.reload();
  await expect(page.getByRole('heading', { name: 'Feedback released' })).toBeVisible();

  await page.getByRole('button', { name: 'Start the demo again' }).click();
  await open(page, `pupil/${first}/homework`);
  await expect(page.getByRole('heading', { name: /is still checking/ })).toBeVisible();
});

test('the keyboard can skip the class grid', async ({ page }) => {
  await open(page, 'teacher');
  const skip = page.getByRole('link', { name: 'Skip the grid' });
  await skip.focus();
  await expect(skip).toBeInViewport();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('heading', { name: 'Themes in the mistakes' })).toBeFocused();
});
