import { href, useRoute } from './shared/route';
import { useStore } from './shared/store';
import { PupilApp } from './pupil/PupilApp';
import { TeacherApp } from './teacher/TeacherApp';

export function App() {
  const [role] = useRoute();
  const { model, reset } = useStore();
  const pupil = role === 'pupil';
  const first = model.pupils[0]?.id ?? '';
  return (
    <>
      <header className="topbar">
        <span className="brand display">Marked work</span>
        <nav className="roles" aria-label="View">
          <a href={href('teacher')} aria-current={!pupil}>Teacher</a>
          <a href={href('pupil', first, 'homework')} aria-current={pupil}>Pupil</a>
        </nav>
        <span style={{ marginLeft: 'auto', fontSize: 14 }}>Mock class. No real pupils.</span>
      </header>
      <main className="wrap">
        {pupil ? <PupilApp /> : <TeacherApp />}
        <footer className="row between muted" style={{ borderTop: '1px solid var(--line)', paddingTop: 14, fontSize: 14 }}>
          <span>{model.results.meta.source === 'claude' ? `Marks come from ${model.results.meta.runs} saved runs of ${model.results.meta.model}.` : 'Sample marks for development.'} Your changes stay in this browser tab. {model.results.assignment.credit}</span>
          <button className="btn" onClick={() => { reset(); window.location.hash = '/teacher'; }}>Start the demo again</button>
        </footer>
      </main>
    </>
  );
}
