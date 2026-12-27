import { useState } from 'react';
import type { ClassHomework } from '../shared/types';
import type { ClassView } from '../shared/model';
import { parts, teacherHref } from '../shared/route';
import { count } from './common';

/** The kinds of mistake in these homeworks. Each one opens a list of pupils. */
export function Mistakes({ view, homeworks, subject }: { view: ClassView; homeworks: ClassHomework[]; subject?: string }) {
  const [open, setOpen] = useState<string | null>(null);
  const all = view.mistakes(homeworks), most = Math.max(...all.map((m) => m.answers));
  return (
    <section aria-labelledby="mistakes">
      <h2 id="mistakes">Kinds of mistake in the class</h2>
      <p className="muted">Choose a kind to see the pupils.</p>
      <div className="t-themes">
        {all.map((m) => (
          <div key={m.code} className="t-theme">
            <button aria-expanded={open === m.code} onClick={() => setOpen(open === m.code ? null : m.code)}>
              <span className="t-theme-name">{m.name}</span>
              <span aria-hidden="true" className="t-bar t-bar-theme"><span style={{ width: `${(m.answers / most) * 100}%` }} /></span>
              <strong className="t-theme-count">{count(m.answers, 'answer')}</strong>
            </button>
            {open === m.code && (
              <div className="t-chips">
                {m.pupils.map(({ pupil, cells }) => (
                  <a key={pupil.id} className="t-chip" href={teacherHref(view.group, subject, pupil.id)}>
                    {pupil.name}: {cells.length}{!subject && ` in ${count(new Set(cells.map((c) => parts(c.homework).subject)).size, 'subject')}`}
                  </a>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
