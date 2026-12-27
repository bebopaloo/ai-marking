import { expect, it } from 'vitest';
import { answerHref, checkHref, groupOf, homeworkLabel, parts, pupilHref, teacherHref } from './route';

it('reads the subject, the number and the class in the name of a homework', () => {
  expect(parts('religious-studies-3')).toEqual({ subject: 'religious-studies', number: 3, group: '9T' });
  expect(parts('religious-studies')).toEqual({ subject: 'religious-studies', number: 1, group: '9T' });
  expect(parts('french-4').group).toBe('9S');
  expect([homeworkLabel('french'), homeworkLabel('french-4')]).toEqual(['Homework 1', 'Homework']);
  expect(['c12', 'c13'].map(groupOf)).toEqual(['9T', '9S']);
});

it('makes an address for each of the six views', () => {
  expect([teacherHref('9T'), teacherHref('9T', 'french'), teacherHref('9T', 'all', 'c01'), teacherHref('9T', 'french', 'c01'), pupilHref('c01'), pupilHref('c01', 'french')])
    .toEqual(['#/teacher/9T', '#/teacher/9T/french', '#/teacher/9T/all/c01', '#/teacher/9T/french/c01', '#/pupil/c01', '#/pupil/c01/french']);
  expect(answerHref('french-2', 'c01', 'q3')).toBe('#/teacher/9T/french/c01/french-2/q3');
  expect(checkHref('french-4')).toBe('#/teacher/9S/french/check/french-4');
});
