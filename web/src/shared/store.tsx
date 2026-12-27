import { createContext, useCallback, useContext, useEffect, useMemo, useState, type Context, type ReactNode } from 'react';
import { checkPractice, ClassModel, ClassView, keyOf, sessionOf, type Saved, type Session } from './model';
import { groupOf } from './route';
import type { ClassData, Feedback, Group, PupilText, ResultAnswer, Results } from './types';

// The changes stay in this browser tab. A blocked or damaged store starts a new demo.
const PLACE = 'marked-work';
const NOTHING: Saved = { homeworks: {}, shared: {} };
const load = (): Saved => { try { return { ...NOTHING, ...JSON.parse(sessionStorage.getItem(PLACE) ?? '{}') }; } catch { return NOTHING; } };
const keep = (s: Saved) => { try { sessionStorage.setItem(PLACE, JSON.stringify(s)); } catch { /* the app still works without storage */ } };

interface AppStore {
  saved: Saved;
  classes: Record<Group, ClassView>;
  classOf: (pupilId: string) => ClassView;
  share: (claimId: string, text: PupilText | null) => void;
  change: (homework: string, fn: (s: Session) => Partial<Session>) => void;
  reset: () => void;
}
const AppCtx = createContext<AppStore | null>(null);
function useStore<T>(context: Context<T | null>): T {
  const store = useContext(context);
  if (!store) throw new Error('This part of the app needs its provider');
  return store;
}

export function AppProvider({ classes, initial, children }: { classes: Record<Group, ClassData>; initial?: Saved; children: ReactNode }) {
  const [saved, setSaved] = useState<Saved>(() => initial ?? load());
  const update = useCallback((fn: (s: Saved) => Saved) => setSaved((s) => { const next = fn(s); keep(next); return next; }), []);
  const store = useMemo<AppStore>(() => {
    const views = { '9T': new ClassView(classes['9T'], saved), '9S': new ClassView(classes['9S'], saved) };
    return {
      saved,
      classes: views,
      classOf: (pupilId) => views[groupOf(pupilId)],
      share: (id, text) => update((s) => ({ ...s, shared: { ...s.shared, [id]: text } })),
      change: (homework, fn) => update((s) => { const now = sessionOf(s, homework); return { ...s, homeworks: { ...s.homeworks, [homework]: { ...now, ...fn(now) } } }; }),
      reset: () => update(() => NOTHING),
    };
  }, [classes, saved, update]);
  return <AppCtx value={store}>{children}</AppCtx>;
}
export const useApp = () => useStore(AppCtx);

// Each homework file loads once, when a screen needs it.
const files = new Map<string, Promise<Results>>();
const seen = new Map<string, Results>();
export const readFile = <T,>(file: string) => fetch(`./data/${file}.json`).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<T>; });
const homeworkFile = (name: string) => {
  let file = files.get(name);
  if (!file) {
    file = readFile<Results>(name).then((r) => { seen.set(name, r); return r; });
    file.catch(() => files.delete(name)); // The next visit tries again.
    files.set(name, file);
  }
  return file;
};

/** The homeworks with the teacher's decisions. It is null until the files are here. */
export function useHomeworks(names: string[]): { models: ClassModel[] | null; error: string | null } {
  const { saved } = useApp();
  const wanted = names.join(' ');
  const [error, setError] = useState<string | null>(null);
  const [, redraw] = useState(0);
  useEffect(() => {
    let open = true;
    setError(null);
    Promise.all(wanted.split(' ').map(homeworkFile)).then(() => { if (open) redraw((n) => n + 1); }).catch((e: unknown) => { if (open) setError(String(e)); });
    return () => { open = false; };
  }, [wanted]);
  const models = useMemo(() => {
    const all = wanted.split(' ').map((n) => [n, seen.get(n)] as const);
    return all.every(([, r]) => r) ? all.map(([n, r]) => new ClassModel(n, r!, sessionOf(saved, n))) : null;
  // `seen` fills outside React, and `redraw` then runs this again through its new length.
  }, [wanted, saved, seen.size]); // eslint-disable-line
  return { models, error };
}

interface HomeworkStore {
  model: ClassModel;
  decide: (a: ResultAnswer, marks: number) => void;
  edit: (a: ResultAnswer, change: Partial<Feedback>) => void;
  handBack: (pupilId: string, choice: 'rewrite' | 'mark') => void;
  release: () => void;
  typePractice: (a: ResultAnswer, value: string) => void;
  checkPracticeAnswer: (a: ResultAnswer) => void;
}
const HomeworkCtx = createContext<HomeworkStore | null>(null);

/** The screens inside it work on one homework. */
export function HomeworkProvider({ model, children }: { model: ClassModel; children: ReactNode }) {
  const { change } = useApp();
  const store = useMemo<HomeworkStore>(() => {
    const update = (fn: (s: Session) => Partial<Session>) => change(model.name, fn);
    const key = (a: ResultAnswer) => keyOf(a.pupil_id, a.question_id);
    return {
      model,
      decide: (a, marks) => update((s) => ({ decisions: { ...s.decisions, [key(a)]: marks } })),
      edit: (a, words) => update((s) => ({ edits: { ...s.edits, [key(a)]: { ...s.edits[key(a)], ...words } } })),
      handBack: (pupilId, choice) => update((s) => ({ handBacks: { ...s.handBacks, [pupilId]: choice } })),
      release: () => update(() => (model.readyToRelease ? { released: true } : {})),
      typePractice: (a, value) => update((s) => ({ practice: { ...s.practice, [key(a)]: { value, status: null } } })),
      checkPracticeAnswer: (a) => update((s) => {
        const value = s.practice[key(a)]?.value ?? '';
        return { practice: { ...s.practice, [key(a)]: { value, status: checkPractice(model.question(a.question_id), value) } } };
      }),
    };
  }, [model, change]);
  return <HomeworkCtx value={store}>{children}</HomeworkCtx>;
}
export const useHomework = () => useStore(HomeworkCtx);
