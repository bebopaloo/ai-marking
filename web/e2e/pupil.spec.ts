import { expect } from '@playwright/test';
import { decide, flagged, messy, open, otherMark, question, releaseClass, results, reviewAndRelease, sample, extra, test, total } from './app';

test('edited feedback and a changed mark reach the pupil', async ({ page }) => {
  const changed = flagged[0] ?? sample[0];
  test.skip(!changed, 'the results file has nothing to review');
  const a = changed!;
  const mark = otherMark(a);
  const words = 'Show each step on a new line.';

  await open(page, `teacher/answer/${a.pupil_id}/${a.question_id}`);
  await page.getByRole('button', { name: 'Edit' }).click();
  await page.getByLabel('What went well').fill(words);
  for (const x of flagged) await decide(page, x, x === a ? mark : x.suggested_marks);
  for (const x of sample) await decide(page, x, x === a ? mark : x.suggested_marks);
  // A changed sample mark adds the extra checks.
  if (sample.includes(a)) for (const x of extra) await decide(page, x);
  await releaseClass(page);

  await open(page, `pupil/${a.pupil_id}/homework/${a.question_id}`);
  const q = question(a.question_id);
  await expect(page.getByRole('link', { name: `Q${q.number}: ${mark}/${q.marks} marks` })).toBeVisible();
  await expect(page.locator('.pupil-total')).toContainText(String(total(a.pupil_id, { [`${a.pupil_id}/${a.question_id}`]: mark })));
  await expect(page.getByRole('region', { name: 'My feedback' })).toContainText(words);
});

test('a pupil answers a practice question wrongly and then correctly', async ({ page }) => {
  // A flagged answer can change its mark, so pick an unflagged one with lost marks.
  const a = results.answers.find((x) => !x.flag && !messy.some((p) => p.id === x.pupil_id) && x.suggested_marks < question(x.question_id).marks)!;
  test.skip(!a, 'no pupil lost a mark');
  await reviewAndRelease(page);
  await open(page, `pupil/${a.pupil_id}/homework/${a.question_id}`);
  const field = page.getByLabel('Your answer');
  const result = page.locator('.pupil-result');
  await field.fill('not the answer');
  await page.getByRole('button', { name: 'Check' }).click();
  await expect(result).toContainText('Not yet');
  await field.fill(question(a.question_id).practice.accepted[0]!);
  await page.getByRole('button', { name: 'Check' }).click();
  await expect(result).toContainText('Correct');
});

test('a pupil with a messy paper sees a tidy example and no marks', async ({ page }) => {
  test.skip(messy.length === 0, 'no paper is too messy');
  const p = messy[0]!;
  await reviewAndRelease(page);
  await open(page, `pupil/${p.id}/homework`);
  await expect(page.getByRole('heading', { level: 1, name: /please write .* again/ })).toBeVisible();
  await expect(page.getByRole('img', { name: /^A tidy answer/ })).toBeVisible();
  await expect(page.locator('.pupil-total')).toHaveCount(0);
  await expect(page.getByRole('region', { name: 'My feedback' })).toHaveCount(0);
});

test('the teacher can mark a messy paper as it is', async ({ page }) => {
  test.skip(messy.length === 0, 'no paper is too messy');
  const p = messy[0]!;
  const unsure = results.answers.filter((a) => a.pupil_id === p.id && a.flag);
  await open(page, `teacher/hand-back/${p.id}`);
  await page.getByRole('button', { name: 'Mark it as it is' }).click();
  await open(page, 'teacher');
  await expect(page.getByRole('heading', { name: `Decide ${flagged.length + unsure.length} flagged answers` })).toBeVisible();
});
