import { PupilApp } from './pupil/PupilApp';
import { groupOf, pupilHref, teacherHref, useRoute, go } from './shared/route';
import { useApp } from './shared/store';
import { TeacherApp } from './teacher/TeacherApp';

export function App() {
  const [role, first = '', second = '', third = ''] = useRoute();
  const { classes, reset } = useApp();
  const pupil = role === 'pupil';
  // The other tab opens for the same pupil and subject.
  const inClass = pupil ? groupOf(first) : first === '9S' ? '9S' : '9T';
  const chosen = pupil ? first : classes[inClass].pupil(third)?.id;
  const subject = classes[inClass].subject(second)?.id;
  return (
    <>
      <header className="topbar">
        <span className="brand display">Marked work</span>
        <nav className="roles" aria-label="View">
          <a href={teacherHref(inClass, subject, pupil ? first : chosen)} aria-current={!pupil}>Teacher</a>
          <a href={pupilHref(chosen ?? classes[inClass].pupils[0]!.id, subject)} aria-current={pupil}>Pupil</a>
        </nav>
        <a className="how" href="./whitepaper.html">How it works</a>
        <span className="mock">Mock classes. No real pupils.</span>
      </header>
      <main className="wrap">
        {pupil ? <PupilApp /> : <TeacherApp />}
        <footer className="row between muted">
          <span>Claude marked each page image once, and these marks are saved. Your changes stay in this browser tab. The questions are our own.</span>
          <button className="btn" onClick={() => { reset(); go(teacherHref('9T')); }}>Start the demo again</button>
        </footer>
      </main>
    </>
  );
}
