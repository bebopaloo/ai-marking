import { useSyncExternalStore } from 'react';

// Hash routes work on any static host. Examples:
//   #/teacher  #/teacher/review/p02/q4  #/teacher/release  #/teacher/questions/q6  #/teacher/pupils/p01
//   #/teacher/hand-back/p13  #/teacher/answer/p01/q3  #/pupil/p01/homework/q3  #/pupil/p01/plans
//   #/test  #/catch  #/profile/p04
// The science homework has the same routes after its name: #/science/teacher  #/science/pupil/p01/plans
// The ten subjects come after their own name: #/ten  #/ten/patterns/c04  #/ten/french/teacher
export const TEN = {
  maths: 'Maths', physics: 'Physics', chemistry: 'Chemistry', biology: 'Biology', history: 'History', geography: 'Geography',
  'religious-studies': 'Religious studies', french: 'French', spanish: 'Spanish', 'computer-science': 'Computer science',
} as const;
export type TenSubject = keyof typeof TEN;
export type Subject = 'maths' | 'science' | `ten/${TenSubject}`;
export const isTen = (name = ''): name is TenSubject => Object.hasOwn(TEN, name);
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
