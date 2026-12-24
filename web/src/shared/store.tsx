import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';
import { checkPractice, ClassModel, emptySession, keyOf, type Session } from './model';
import type { Feedback, ResultAnswer, Results } from './types';

interface Store {
  model: ClassModel;
  decide: (a: ResultAnswer, marks: number) => void;
  edit: (a: ResultAnswer, change: Partial<Feedback>) => void;
  handBack: (pupilId: string, choice: 'rewrite' | 'mark') => void;
  release: () => void;
  typePractice: (a: ResultAnswer, value: string) => void;
  checkPracticeAnswer: (a: ResultAnswer) => void;
  reset: () => void;
}
const Ctx = createContext<Store | null>(null);
const SAVE = 'marked-work-session';

// The teacher's changes stay in this browser tab. A blocked or damaged store starts a new session.
const load = (): Session => {
  try { const raw = sessionStorage.getItem(SAVE); return raw ? { ...emptySession, ...JSON.parse(raw) } : emptySession; } catch { return emptySession; }
};
const save = (s: Session) => { try { sessionStorage.setItem(SAVE, JSON.stringify(s)); } catch { /* the app still works without storage */ } };

export function StoreProvider({ results, initial, children }: { results: Results; initial?: Session; children: ReactNode }) {
  const [session, setSession] = useState<Session>(() => initial ?? load());
  const update = useCallback((fn: (s: Session) => Session) => setSession((s) => { const next = fn(s); save(next); return next; }), []);
  const store = useMemo<Store>(() => ({
    model: new ClassModel(results, session),
    decide: (a, marks) => update((s) => ({ ...s, decisions: { ...s.decisions, [keyOf(a.pupil_id, a.question_id)]: marks } })),
    edit: (a, change) => update((s) => { const k = keyOf(a.pupil_id, a.question_id); return { ...s, edits: { ...s.edits, [k]: { ...s.edits[k], ...change } } }; }),
    handBack: (pupilId, choice) => update((s) => ({ ...s, handBacks: { ...s.handBacks, [pupilId]: choice } })),
    release: () => update((s) => (new ClassModel(results, s).readyToRelease ? { ...s, released: true } : s)),
    typePractice: (a, value) => update((s) => ({ ...s, practice: { ...s.practice, [keyOf(a.pupil_id, a.question_id)]: { value, status: null } } })),
    checkPracticeAnswer: (a) => update((s) => {
      const k = keyOf(a.pupil_id, a.question_id), value = s.practice[k]?.value ?? '';
      const q = results.assignment.questions.find((x) => x.id === a.question_id)!;
      return { ...s, practice: { ...s.practice, [k]: { value, status: checkPractice(q, value) } } };
    }),
    reset: () => update(() => emptySession),
  }), [results, session, update]);
  return <Ctx value={store}>{children}</Ctx>;
}
export const useStore = () => { const s = useContext(Ctx); if (!s) throw new Error('useStore needs a StoreProvider'); return s; };
