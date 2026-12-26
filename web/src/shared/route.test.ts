// @vitest-environment jsdom
import { afterEach, expect, it } from 'vitest';
import { go, href, hrefIn, inNewClass, isTen, tenLabel, tenName, tenParts } from './route';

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

it('keeps links inside one of the ten subjects', () => {
  window.location.hash = '#/ten/religious-studies/teacher/pupils/c04';
  expect(href('teacher', 'questions')).toBe('#/ten/religious-studies/teacher/questions');
  expect(hrefIn('ten/french', 'pupil', 'c02', 'homework')).toBe('#/ten/french/pupil/c02/homework');
  expect(isTen('patterns')).toBe(false);
  expect(tenParts('religious-studies-3')).toEqual({ subject: 'religious-studies', homework: 3 });
  expect(tenParts('french-5')).toBeNull();
  expect(tenLabel('french-4')).toBe('French');
  expect(['c12', 'c13', 'c24', 'c25', undefined].map(inNewClass)).toEqual([false, true, true, false, false]);
  expect(tenLabel('french')).toBe('French, homework 1');
  expect(tenName('spanish', 2)).toBe('spanish-2');
  expect(isTen('toString')).toBe(false);
});
