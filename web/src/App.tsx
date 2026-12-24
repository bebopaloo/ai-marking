import { CatchScreen } from './catch/CatchScreen';
import { HardScreen } from './hard/HardScreen';
import { href, hrefIn, useRoute, useSubject } from './shared/route';
import { useStore } from './shared/store';
import { PupilApp } from './pupil/PupilApp';
import { TeacherApp } from './teacher/TeacherApp';

/** Turns each URL in a text into a link. A full stop or bracket after a URL stays outside it. */
const linked = (text: string) =>
  text.split(/(https?:\/\/[^\s<>"]*[^\s<>".,;:)\]])/).map((part, i) => (i % 2 ? <a key={i} href={part} rel="noreferrer">{part}</a> : part));

export function App() {
  const [role, ...rest] = useRoute();
  const subject = useSubject();
  const { model, reset } = useStore();
  const pupil = role === 'pupil';
  const test = role === 'test';
  const exercise = role === 'catch';
  const first = (model.markedPupils[0] ?? model.pupils[0])?.id ?? '';
  // The other homework opens for the same pupil, because both homeworks have the same class.
  const same = pupil ? ['pupil', ...rest.slice(0, 2)] : rest[0] === 'pupils' ? ['teacher', ...rest] : ['teacher'];
  return (
    <>
      <header className="topbar">
        <span className="brand display">Marked work</span>
        <nav className="roles" aria-label="View">
          <a href={href('teacher')} aria-current={!pupil && !test && !exercise}>Teacher</a>
          <a href={href('pupil', first, 'homework')} aria-current={pupil}>Pupil</a>
        </nav>
        {!test && !exercise && (
          <nav className="roles" aria-label="Homework">
            <a href={hrefIn('maths', ...same)} aria-current={subject === 'maths'}>Maths</a>
            <a href={hrefIn('science', ...same)} aria-current={subject === 'science'}>Science</a>
          </nav>
        )}
        <a className="how" href="./whitepaper.html">How it works</a>
        <a className="how" href={href('test')} aria-current={test ? 'page' : undefined}>How well does it mark?</a>
        <a className="how" href={href('catch')} aria-current={exercise ? 'page' : undefined}>Catch the AI</a>
        <span style={{ marginLeft: 'auto', fontSize: 14 }}>Mock class. No real pupils.</span>
      </header>
      <main className="wrap">
        {exercise ? <CatchScreen questions={model.questions} /> : test ? <HardScreen questions={model.questions} /> : pupil ? <PupilApp /> : <TeacherApp />}
        <footer className="row between muted" style={{ borderTop: '1px solid var(--line)', paddingTop: 14, fontSize: 14 }}>
          <span className="credit">{model.results.meta.source === 'claude' ? `Marks come from ${model.results.meta.runs} saved runs of ${model.results.meta.model}.` : 'Sample marks for development.'} Your changes stay in this browser tab. {linked(model.results.assignment.credit)}</span>
          <button className="btn" onClick={() => { reset(); window.location.hash = href('teacher'); }}>Start the demo again</button>
        </footer>
      </main>
    </>
  );
}
