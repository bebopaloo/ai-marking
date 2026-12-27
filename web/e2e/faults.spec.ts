import { expect } from '@playwright/test';
import { classes, NAME, open, test, title } from './app';

const aisha = classes['9T'].pupils[0]!;

test.describe('when a file does not load', () => {
  test.use({ expected: /404/ });

  test('the app says so', async ({ page }) => {
    await page.route('**/data/class-9T.json', (route) => route.fulfill({ status: 404 }));
    await open(page, 'teacher/9T');
    await expect(title(page)).toHaveText('The marks did not load');
    await expect(page.getByText('Reload the page.')).toContainText('HTTP 404');
  });

  test('one homework says so, and the next visit tries again', async ({ page }) => {
    await page.route(`**/data/${NAME}.json`, (route) => route.fulfill({ status: 404 }));
    await open(page, `teacher/9T/geography/release/${NAME}`);
    await expect(title(page)).toHaveText('The homework did not load');
    await open(page, 'pupil/c01/geography');
    await expect(page.getByText('Your homework did not load.')).toBeVisible();
    await page.unroute(`**/data/${NAME}.json`);
    await open(page, 'teacher/9T');
    await expect(title(page)).toHaveText('Class 9T in all subjects');
    await open(page, `teacher/9T/geography/release/${NAME}`);
    await expect(title(page)).toHaveText('Not ready to release');
  });
});

test('a damaged store starts a new demo', async ({ page }) => {
  await page.addInitScript(() => sessionStorage.setItem('marked-work', '{damaged'));
  await open(page, 'teacher/9T');
  await expect(title(page)).toHaveText('Class 9T in all subjects');
});

test('the app works in a browser that does not save', async ({ page }) => {
  await page.addInitScript(() => { Storage.prototype.setItem = () => { throw new Error('blocked'); }; });
  await open(page, `teacher/9T/all/${aisha.id}`);
  await page.getByRole('button', { name: 'Stop sharing' }).click();
  await open(page, `pupil/${aisha.id}`);
  await expect(page.getByRole('heading', { name: 'Your subjects', exact: true })).toBeVisible();
  await expect(page.getByText(aisha.claims[0]!.title)).toHaveCount(0);
});

test('an address with a wrong name still gives a screen', async ({ page }) => {
  for (const [route, name] of [
    [`teacher/9T/geography/c01/${NAME}/q99`, 'There is no such answer'],
    ['teacher/9T/geography/c99', 'Geography, class 9T'],
    ['teacher/9T/latin', 'Class 9T in all subjects'],
    ['pupil/c99', `${classes['9S'].pupils[0]!.name.split(' ')[0]}, here is your work in all your subjects`],
    [`pupil/c01/geography/geography-2/q99`, 'Aisha, here is your Geography feedback'],
  ] as const) {
    await open(page, route);
    await expect(title(page), route).toHaveText(name);
  }
});
