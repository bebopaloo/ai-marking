import { ALL, go } from './route';
import type { ClassView } from './model';

/** The row of subjects. A narrow screen shows a list to open in its place. */
export function SubjectTabs({ view, subject, hrefOf }: { view: ClassView; subject: string; hrefOf: (subject: string) => string }) {
  const items = [{ id: ALL, name: 'All subjects' }, ...view.subjects];
  return (
    <>
      <nav className="tabs subjects" aria-label="Subject">
        {items.map((s) => <a key={s.id} href={hrefOf(s.id)} aria-current={s.id === subject ? 'page' : undefined}>{s.name}</a>)}
      </nav>
      <label className="choose subjects-narrow">Subject
        <select value={subject} onChange={(e) => go(hrefOf(e.target.value))}>{items.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}</select>
      </label>
    </>
  );
}
