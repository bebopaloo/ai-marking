import { useSyncExternalStore } from 'react';

// Hash routes work on any static host. Examples:
//   #/teacher  #/teacher/review/p02/q4  #/teacher/release  #/teacher/questions/q6  #/teacher/pupils/p01
//   #/teacher/hand-back/p13  #/teacher/answer/p01/q3  #/pupil/p01/homework/q3  #/pupil/p01/plans
//   #/test  #/catch  #/profile/p04
// The science homework has the same routes after its name: #/science/teacher  #/science/pupil/p01/plans
// The ten subjects come after their own name: #/ten  #/ten/patterns/c04  #/ten/french/teacher
// Homework 2 and 3 of a subject have a number: #/ten/french-2/teacher
// Number 4 is the homework of the second class, 9S. Its results are at #/ten/class-9s
export const TEN = {
  maths: 'Maths', physics: 'Physics', chemistry: 'Chemistry', biology: 'Biology', history: 'History', geography: 'Geography',
  'religious-studies': 'Religious studies', french: 'French', spanish: 'Spanish', 'computer-science': 'Computer science',
} as const;
export type TenSubject = keyof typeof TEN;
export type TenNumber = 1 | 2 | 3 | 4;
export type TenHomework = TenSubject | `${TenSubject}-${2 | 3 | 4}`;
export type Subject = 'maths' | 'science' | `ten/${TenHomework}`;
const isTenSubject = (name: string): name is TenSubject => Object.hasOwn(TEN, name);
export const TEN_SUBJECTS = Object.keys(TEN).filter(isTenSubject);
/** The subject and the number of a homework such as `french-2`. */
export const tenParts = (name = ''): { subject: TenSubject; homework: TenNumber } | null => {
  const [, base = name, number] = /^(.+)-([2-4])$/.exec(name) ?? [];
  return isTenSubject(base) ? { subject: base, homework: number ? (Number(number) as 2 | 3 | 4) : 1 } : null;
};
export const isTen = (name = ''): name is TenHomework => tenParts(name) !== null;
export const tenName = (subject: TenSubject, homework: TenNumber): TenHomework => (homework === 1 ? subject : `${subject}-${homework}`);
/** "French, homework 2". Class 9S has only one homework in each subject, so its name is enough: "French". */
export const tenLabel = (name: TenHomework) => { const { subject, homework } = tenParts(name)!; return homework === 4 ? TEN[subject] : `${TEN[subject]}, homework ${homework}`; };
/** The pupils c13 to c24 are in class 9S. */
export const inNewClass = (pupilId = '') => /^c(1[3-9]|2[0-4])$/.test(pupilId);
const read = () => window.location.hash.replace(/^#\/?/, '');
const listen = (f: () => void) => { window.addEventListener('hashchange', f); return () => window.removeEventListener('hashchange', f); };
const split = (path: string) => {
  const parts = path.split('/').filter(Boolean);
  if (parts[0] === 'ten' && isTen(parts[1])) return { subject: `ten/${parts[1]}` as Subject, route: parts.length > 2 ? parts.slice(2) : ['teacher'] };
  const subject: Subject = parts[0] === 'science' ? 'science' : 'maths';
  return { subject, route: subject === 'science' ? parts.slice(1) : parts };
};
export const useSubject = () => split(useSyncExternalStore(listen, read)).subject;
export const useRoute = () => split(useSyncExternalStore(listen, read)).route;
export const hrefIn = (subject: Subject, ...parts: string[]) => `#/${[...(subject === 'maths' ? [] : [subject]), ...parts].join('/')}`;
/** A link inside the homework that is open. The test, the exercise and the profile belong to no homework. */
export const href = (...parts: string[]) => hrefIn(parts[0] === 'teacher' || parts[0] === 'pupil' ? split(read()).subject : 'maths', ...parts);
export const go = (...parts: string[]) => { window.location.hash = href(...parts); };
