import { useSyncExternalStore } from 'react';

// Hash routes work on any static host. Examples:
//   #/teacher  #/teacher/review/p02/q4  #/teacher/release  #/teacher/questions/q6  #/teacher/pupils/p01
//   #/teacher/hand-back/p13  #/teacher/answer/p01/q3  #/pupil/p01/homework/q3  #/pupil/p01/plans
//   #/test  #/catch
const read = () => window.location.hash.replace(/^#\/?/, '');
const listen = (f: () => void) => { window.addEventListener('hashchange', f); return () => window.removeEventListener('hashchange', f); };
export const useRoute = () => useSyncExternalStore(listen, read).split('/').filter(Boolean);
export const href = (...parts: string[]) => `#/${parts.join('/')}`;
export const go = (...parts: string[]) => { window.location.hash = `/${parts.join('/')}`; };
