import { useSyncExternalStore } from 'react';
import type { Group } from './types';

// Hash routes work on any static host. The teacher chooses a class, a subject and a pupil:
//   #/teacher/9T                    the class in all the subjects
//   #/teacher/9T/french             the class in one subject
//   #/teacher/9T/all/c01            one pupil in all the subjects
//   #/teacher/9T/french/c01         one pupil in one subject
//   #/teacher/9T/french/c01/french-2/q3         one answer
//   #/teacher/9T/french/question/french-2/q3    one question in the class
//   #/teacher/9T/french/check/french-2/c01/q3   an answer to check. With no question, it is an untidy paper
//   #/teacher/9T/french/release/french-2
// The pupil chooses a subject:
//   #/pupil/c01   #/pupil/c01/french   #/pupil/c01/french/french-2/q3
export const GROUPS: Group[] = ['9T', '9S'];
export const ALL = 'all';

/** The subject and the number of a homework such as `french-2`. Number 4 is the homework of class 9S. */
export const parts = (homework: string) => {
  const [, subject = homework, number = '1'] = /^(.+)-([2-4])$/.exec(homework) ?? [];
  return { subject, number: Number(number), group: (number === '4' ? '9S' : '9T') as Group };
};
/** Class 9S has only one homework in each subject, so it needs no number. */
export const homeworkLabel = (homework: string) => { const { number } = parts(homework); return number === 4 ? 'Homework' : `Homework ${number}`; };
/** The pupils c13 to c24 are in class 9S. */
export const groupOf = (pupilId: string): Group => (Number(pupilId.slice(1)) > 12 ? '9S' : '9T');

const link = (...path: (string | undefined)[]) => `#/${path.filter(Boolean).join('/')}`;
export const teacherHref = (group: Group, subject = ALL, pupilId?: string) => link('teacher', group, subject === ALL && !pupilId ? undefined : subject, pupilId);
export const pupilHref = (pupilId: string, subject = ALL, homework?: string, questionId?: string) => link('pupil', pupilId, subject === ALL ? undefined : subject, homework, questionId);
const inside = (homework: string, ...rest: (string | undefined)[]) => { const { subject, group } = parts(homework); return link('teacher', group, subject, ...rest); };
export const answerHref = (homework: string, pupilId: string, questionId: string) => inside(homework, pupilId, homework, questionId);
export const questionHref = (homework: string, questionId: string) => inside(homework, 'question', homework, questionId);
export const checkHref = (homework: string, pupilId?: string, questionId?: string) => inside(homework, 'check', homework, pupilId, questionId);
export const releaseHref = (homework: string) => inside(homework, 'release', homework);

const read = () => window.location.hash;
const listen = (f: () => void) => { window.addEventListener('hashchange', f); return () => window.removeEventListener('hashchange', f); };
export const useRoute = () => useSyncExternalStore(listen, read).replace(/^#\/?/, '').split('/').filter(Boolean);
export const go = (href: string) => { window.location.hash = href; };
