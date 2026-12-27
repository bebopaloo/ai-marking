import { CatchScreen } from './catch/CatchScreen';
import { HardScreen } from './hard/HardScreen';
import { ProfileScreen } from './profile/ProfileScreen';
import { href, hrefIn, inNewClass, TEN, TEN_SUBJECTS, tenName, tenParts, useRoute, useSubject } from './shared/route';
import { useStore } from './shared/store';
import type { Results } from './shared/types';
import { PupilApp } from './pupil/PupilApp';
import { TeacherApp } from './teacher/TeacherApp';
import { TenScreen } from './ten/TenScreen';

export type TwoHomeworks = Record<'maths' | 'science', Results>;

/** Turns each URL in a text into a link. A full stop or bracket after a URL stays outside it. */
const linked = (text: string) =>
  text.split(/(https?:\/\/[^\s<>"]*[^\s<>".,;:)\]])/).map((part, i) => (i % 2 ? <a key={i} href={part} rel="noreferrer">{part}</a> : part));

export function App({ homeworks }: { homeworks: TwoHomeworks }) {
  const [role, ...rest] = useRoute();
  const subject = useSubject();
  const { model, reset } = useStore();
  const pupil = role === 'pupil';
  const test = role === 'test';
  const exercise = role === 'catch';
  const profile = role === 'profile';
  // The ten subjects have a class of their own. `ten` is true on their two screens and in each of their homeworks.
  const overview = role === 'ten';
  const inTen = subject.startsWith('ten/');
  const ten = overview || inTen;
  const open = tenParts(subject.slice(4));
  const tenPupil = pupil ? rest[0] : rest[0] === 'pupils' || rest[0] === 'answer' || rest[0] === 'patterns' ? rest[1] : undefined;
  // Class 9S has other pupils, so a link to the other class does not keep the pupil.
  const newClass = open?.homework === 4 || (overview && (rest[0] === 'class-9s' || inNewClass(tenPupil)));
  const tenRest = pupil && tenPupil ? ['pupil', tenPupil, 'homework'] : tenPupil ? ['teacher', 'pupils', tenPupil] : ['teacher'];
  const first = (model.markedPupils[0] ?? model.pupils[0])?.id ?? '';
  // The other homework opens for the same pupil, because both homeworks have the same class.
  const same = pupil ? ['pupil', ...rest.slice(0, 2)] : rest[0] === 'pupils' ? ['teacher', ...rest] : profile && rest[0] ? ['teacher', 'pupils', rest[0]] : ['teacher'];
  return (
    <>
      <header className="topbar">
        <span className="brand display">Marked work</span>
        <nav className="roles" aria-label="View">
          <a href={href('teacher')} aria-current={!pupil && !test && !exercise && !overview}>Teacher</a>
          <a href={href('pupil', first, 'homework')} aria-current={pupil}>Pupil</a>
        </nav>
        {!test && !exercise && !ten && (
          <nav className="roles" aria-label="Homework">
            <a href={hrefIn('maths', ...same)} aria-current={subject === 'maths' && !profile}>Maths</a>
            <a href={hrefIn('science', ...same)} aria-current={subject === 'science'}>Science</a>
            {/* A profile is for the teacher only. */}
            {!pupil && <a href={href('profile', ...(rest[0] === 'pupils' && rest[1] ? [rest[1]] : profile ? rest : []))} aria-current={profile}>Both</a>}
          </nav>
        )}
        <a className="how" href="#/ten" aria-current={ten ? 'page' : undefined}>Ten subjects</a>
        <a className="how" href="./whitepaper.html">How it works</a>
        <a className="how" href={href('test')} aria-current={test ? 'page' : undefined}>How well does it mark?</a>
        <a className="how" href={href('catch')} aria-current={exercise ? 'page' : undefined}>Catch the AI</a>
        <span style={{ marginLeft: 'auto', fontSize: 14 }}>Mock class. No real pupils.</span>
      </header>
      <main className="wrap">
        {ten && (
          <nav className="tabs" aria-label="Ten subjects">
            <a href={newClass ? '#/ten/class-9s' : '#/ten'} aria-current={overview && rest[0] !== 'patterns' ? 'page' : undefined}>Results</a>
            <a href={`#/ten/patterns${tenPupil ? `/${tenPupil}` : newClass ? '/c13' : ''}`} aria-current={rest[0] === 'patterns' && overview ? 'page' : undefined}>Patterns</a>
            {TEN_SUBJECTS.map((s) => <a key={s} href={hrefIn(`ten/${tenName(s, open?.homework ?? (newClass ? 4 : 1))}`, ...tenRest)} aria-current={inTen && open?.subject === s ? 'page' : undefined}>{TEN[s]}</a>)}
          </nav>
        )}
        {overview && (
          <nav className="tabs" aria-label="Class">
            <a href={rest[0] === 'patterns' ? '#/ten/patterns' : '#/ten'} aria-current={newClass ? undefined : 'page'}>Class 9T</a>
            <a href={rest[0] === 'patterns' ? '#/ten/patterns/c13' : '#/ten/class-9s'} aria-current={newClass ? 'page' : undefined}>Class 9S, new patterns</a>
          </nav>
        )}
        {inTen && open && (
          <nav className="tabs" aria-label="Homework">
            {([1, 2, 3, 4] as const).map((n) => <a key={n} href={hrefIn(`ten/${tenName(open.subject, n)}`, ...((n === 4) === newClass ? tenRest : ['teacher']))} aria-current={open.homework === n ? 'page' : undefined}>{n === 4 ? 'Class 9S' : `Homework ${n}`}</a>)}
          </nav>
        )}
        {overview ? <TenScreen /> : profile ? <ProfileScreen homeworks={homeworks} /> : exercise ? <CatchScreen questions={model.questions} /> : test ? <HardScreen questions={model.questions} /> : pupil ? <PupilApp /> : <TeacherApp />}
        <footer className="row between muted" style={{ borderTop: '1px solid var(--line)', paddingTop: 14, fontSize: 14 }}>
          <span className="credit">{model.results.meta.source === 'claude' ? `Marks come from ${overview ? 1 : model.results.meta.runs} saved run${overview || model.results.meta.runs === 1 ? '' : 's'} of ${model.results.meta.model}.` : 'Sample marks for development.'} Your changes stay in this browser tab. {linked(overview ? 'The questions are our own.' : profile ? model.results.assignment.credit.replace('maths units', 'maths and science units') : model.results.assignment.credit)}</span>
          <button className="btn" onClick={() => { reset(); window.location.hash = href('teacher'); }}>Start the demo again</button>
        </footer>
      </main>
    </>
  );
}
