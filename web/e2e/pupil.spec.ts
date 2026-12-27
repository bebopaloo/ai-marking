import { expect } from '@playwright/test';
import { classes, homework, open, test, title } from './app';

const NAME = 'french-2', results = homework(NAME);
const { questions } = results.assignment;

test('a practice answer gets a check, and the plan shows that it is done', async ({ page }) => {
  const lost = results.answers.find((a) => a.pupil_id === 'c01' && a.suggested_marks < questions.find((q) => q.id === a.question_id)!.marks)!;
  const question = questions.find((q) => q.id === lost.question_id)!;
  await open(page, `pupil/c01/french/${NAME}/${lost.question_id}`);
  const box = page.getByLabel('Your answer');
  await box.fill('zzz');
  await page.getByRole('button', { name: 'Check' }).click();
  await expect(page.getByText('Not yet.')).toBeVisible();
  await box.fill(question.practice.accepted[0]!);
  await page.getByRole('button', { name: 'Check' }).click();
  await expect(page.getByText('✓ Correct.')).toBeVisible();
  await expect(page.getByRole('link', { name: `Homework 2, Q${question.id.slice(1)} ✓ done` })).toBeVisible();
});

test('the pupil screens never show a correct answer, a mark scheme or a note for the teacher', async ({ page }) => {
  for (const { pupil } of results.pupils.slice(0, 4)) {
    for (const q of questions) {
      await open(page, `pupil/${pupil.id}/french/${NAME}/${q.id}`);
      await expect(page.getByRole('region', { name: 'My feedback' })).toBeVisible();
      const text = await page.locator('main').innerText();
      for (const secret of [q.answer, ...q.scheme.map((s) => s.text), results.pupils.find((p) => p.pupil.id === pupil.id)!.pattern]) if (secret) expect(text).not.toContain(secret);
    }
  }
});

test('a pupil with no marks yet reads that the teacher still checks the work', async ({ page }) => {
  const pupil = classes['9S'].pupils[0]!, { teacher } = homework('french-4').assignment;
  await open(page, `pupil/${pupil.id}`);
  await page.getByRole('link', { name: 'French' }).first().click();
  await expect(title(page)).toContainText('French feedback');
  await expect(page.getByText(`${teacher} is still checking this homework.`)).toBeVisible();
  await expect(page.getByText('You will see your marks and feedback here when your teacher releases them.')).toBeVisible();
  await expect(page.getByRole('region', { name: 'My answers' })).toHaveCount(0);
});

test('an empty practice answer gets a request to type first', async ({ page }) => {
  await open(page, 'pupil/c01/french');
  await page.getByRole('button', { name: 'Check' }).click();
  await expect(page.getByText('Type your answer first.')).toBeVisible();
});
