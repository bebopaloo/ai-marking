// @vitest-environment jsdom
import { afterEach, expect, it } from 'vitest';
import { go, href, hrefIn } from './route';

afterEach(() => { window.location.hash = ''; });

it('keeps links inside the homework that is open', () => {
  expect(href('teacher', 'pupils')).toBe('#/teacher/pupils');
  window.location.hash = '#/science/pupil/p01/homework';
  expect(href('pupil', 'p01', 'plans')).toBe('#/science/pupil/p01/plans');
  expect(href('test')).toBe('#/test');
  expect(hrefIn('maths', 'teacher')).toBe('#/teacher');
  go('teacher', 'release');
  expect(window.location.hash).toBe('#/science/teacher/release');
});
