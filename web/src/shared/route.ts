import { useSyncExternalStore } from 'react';

// Hash routes work on any static host. Examples:
//   #/teacher  #/teacher/review/p02/q4  #/teacher/release  #/teacher/questions/q6  #/teacher/pupils/p01
//   #/teacher/hand-back/p13  #/teacher/answer/p01/q3  #/pupil/p01/homework/q3  #/pupil/p01/plans
//   #/test  #/catch  #/profile/p04
// The science homework has the same routes after its name: #/science/teacher  #/science/pupil/p01/plans
export type Subject = 'maths' | 'science';
const read = () => window.location.hash.replace(/^#\/?/, '');
const listen = (f: () => void) => { window.addEventListener('hashchange', f); return () => window.removeEventListener('hashchange', f); };
const split = (path: string) => {
  const parts = path.split('/').filter(Boolean);
  const subject: Subject = parts[0] === 'science' ? 'science' : 'maths';
  return { subject, route: subject === 'science' ? parts.slice(1) : parts };
};
export const useSubject = () => split(useSyncExternalStore(listen, read)).subject;
export const useRoute = () => split(useSyncExternalStore(listen, read)).route;
export const hrefIn = (subject: Subject, ...parts: string[]) => `#/${[...(subject === 'science' ? ['science'] : []), ...parts].join('/')}`;
/** A link inside the homework that is open. The test, the exercise and the profile belong to no homework. */
export const href = (...parts: string[]) => hrefIn(parts[0] === 'teacher' || parts[0] === 'pupil' ? split(read()).subject : 'maths', ...parts);
export const go = (...parts: string[]) => { window.location.hash = href(...parts); };
