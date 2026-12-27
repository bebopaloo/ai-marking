import { expect } from '@playwright/test';
import { classes, open, test, title } from './app';

const [aisha] = classes['9T'].pupils;

test('two choices give the four views of the teacher, and each choice keeps the other', async ({ page }) => {
  await open(page, 'teacher');
  await expect(title(page)).toHaveText('Class 9T in all subjects');
  await expect(page.getByRole('region', { name: 'Table of marks' }).getByRole('row')).toHaveCount(14);
  const subjects = page.getByRole('navigation', { name: 'Subject' }), pupil = page.getByRole('combobox', { name: 'Pupil' });
  await subjects.getByRole('link', { name: 'Physics' }).click();
  await expect(title(page)).toHaveText('Physics, class 9T');
  await pupil.selectOption(aisha!.name);
  await expect(title(page)).toHaveText(`${aisha!.name} in Physics`);
  await subjects.getByRole('link', { name: 'All subjects' }).click();
  await expect(title(page)).toHaveText(`${aisha!.name} in all subjects`);
  await pupil.selectOption('Whole class');
  await expect(title(page)).toHaveText('Class 9T in all subjects');
  await page.getByRole('link', { name: 'Class 9S' }).click();
  await expect(title(page)).toHaveText('Class 9S in all subjects');
});

test('the pupil has a view of all subjects and a view of one', async ({ page }) => {
  await open(page, 'pupil');
  await expect(title(page)).toContainText('all your subjects');
  await page.getByRole('link', { name: 'Chemistry' }).last().click();
  await expect(title(page)).toContainText('Chemistry feedback');
  await expect(page.getByRole('region', { name: 'My feedback' })).toBeVisible();
  await page.getByLabel('View as').selectOption({ label: classes['9S'].pupils[0]!.name });
  await expect(title(page)).toContainText('Chemistry feedback');
  await expect(title(page)).toContainText(classes['9S'].pupils[0]!.name.split(' ')[0]!);
});

test('the pupil finds the name of a pattern that crosses subjects in the view of all subjects', async ({ page }) => {
  const freya = classes['9T'].pupils.find((p) => p.id === 'c05')!;
  await open(page, `pupil/${freya.id}`);
  await expect(page.getByRole('article', { name: freya.claims[0]!.title })).toContainText('Seen in all ten subjects.');
});

test('each claim leads from the class to the evidence, and back from an answer', async ({ page }) => {
  await open(page, 'teacher/9T');
  const claim = aisha!.claims[0]!;
  await page.getByRole('region', { name: 'Patterns in the work of one pupil' }).getByRole('link', { name: aisha!.name }).click();
  const card = page.getByRole('article', { name: claim.title });
  await expect(card).toContainText(`${claim.seen} answers in all ten subjects`);
  const image = card.getByRole('img').first();
  await expect.poll(() => image.evaluate((el: HTMLImageElement) => el.naturalWidth)).toBeGreaterThan(0);
  await card.getByRole('link').first().click();
  await expect(page.getByRole('heading', { name: 'Mark scheme' })).toBeVisible();
  await page.getByRole('link', { name: `Back to ${aisha!.name}` }).click();
  await expect(title(page)).toHaveText(`${aisha!.name} in all subjects`);
});

test('the pupil sees a pattern only after the teacher shares it', async ({ page }) => {
  const pupil = classes['9T'].pupils.find((p) => p.claims[0]?.subjects.length === 1)!, claim = pupil.claims[0]!, words = 'Say why it happens. Use the word because.';
  await open(page, `pupil/${pupil.id}`);
  await expect(page.getByRole('heading', { name: 'Your subjects', exact: true })).toBeVisible();
  await expect(page.getByText(claim.title)).toHaveCount(0);
  await open(page, `teacher/9T/all/${pupil.id}`);
  const first = pupil.name.split(' ')[0]!;
  await page.getByRole('button', { name: `Share with ${first}` }).click();
  await page.getByLabel('What to try next').fill(words);
  await page.getByRole('button', { name: `Share with ${first}` }).click();
  await expect(page.getByRole('status')).toContainText('Shared');
  await open(page, `pupil/${pupil.id}`);
  const card = page.getByRole('article', { name: claim.title });
  await expect(card).toContainText(words);
  await expect(card).not.toContainText(claim.text); // The teacher's words stay with the teacher.
  await open(page, `teacher/9T/all/${pupil.id}`);
  await page.getByRole('button', { name: 'Stop sharing' }).click();
  await open(page, `pupil/${pupil.id}`);
  await expect(page.getByRole('heading', { name: 'Your subjects', exact: true })).toBeVisible();
  await expect(page.getByText(claim.title)).toHaveCount(0);
});
