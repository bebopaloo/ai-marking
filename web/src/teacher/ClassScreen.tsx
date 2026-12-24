import { useState } from 'react';
import { href } from '../shared/route';
import { useStore } from '../shared/store';
import type { Theme } from '../shared/types';
import { answerHref, count, handBackHref, Heading, look, reviewHref } from './common';

export function ClassScreen() {
  const { model } = useStore();
  const { assignment } = model.results;
  return (
    <>
      <Heading
        sub={`${assignment.class_name}, ${assignment.teacher}. ${count(model.pupils.length, 'pupil')}, ${count(model.questions.length, 'question')}, ${count(model.maxTotal, 'mark')}.`}
        aside={<p><span className="display t-big">{model.classAverage.toFixed(1)}</span><span className="muted"> of {model.maxTotal}, {model.markedPupils.length < model.pupils.length ? `average of ${count(model.markedPupils.length, 'marked paper')}` : 'class average'}</span></p>}
      >
        {assignment.title}
      </Heading>
      <Steps />
      <SkipGrid />
      <Grid />
      <Themes />
    </>
  );
}

function Steps() {
  const { model } = useStore();
  const { released } = model.session;
  const flagged = model.flagged.length;
  const flaggedDone = model.doneCount(model.flagged);
  const sampleDone = model.doneCount(model.sample);
  const nextFlagged = model.flagged.find((a) => !model.isDecided(a));
  const nextSample = model.sample.find((a) => !model.isDecided(a));
  const extra = model.sample.length - model.baseSample.length;
  const pupils = count(model.pupils.length, 'pupil');
  const papers = model.suggestedHandBacks;
  const paper = model.openHandBacks[0];
  const names = papers.map((p) => p.pupil.name).join(', ').replace(/, ([^,]*)$/, ' and $1');
  return (
    <section aria-label="Release steps">
      <ol className="t-steps">
        {papers.length > 0 && (
          <li className={`card ${paper ? 'alert' : 'tint'}`}>
            <h2>{paper ? `${count(papers.length, 'paper')} too messy to mark` : 'Messy papers decided'}</h2>
            <p>{paper ? `The AI suggests that ${names} ${papers.length === 1 ? 'writes' : 'write'} it again.` : `${papers.length - papers.filter((p) => !model.handBack(p.pupil.id)).length} of ${papers.length} to write again.`}</p>
            {paper && <a className="btn btn-primary" href={handBackHref(paper.pupil.id)}>{papers.length === 1 ? 'Look at the paper' : 'Look at the papers'}</a>}
          </li>
        )}
        <li className={`card ${nextFlagged ? 'alert' : 'tint'}`}>
          <h2>{nextFlagged ? `Decide ${count(flagged, 'flagged answer')}` : 'Flagged answers decided'}</h2>
          <p>{flaggedDone} of {flagged} done. The AI needs your decision on these marks.</p>
          {nextFlagged && <a className="btn btn-primary" href={reviewHref(nextFlagged)}>{flaggedDone ? 'Continue' : 'Start review'}</a>}
        </li>
        <li className={`card ${nextSample ? '' : 'tint'}`}>
          <h2>{nextSample ? 'Check a random sample' : 'Sample checked'}</h2>
          <p>
            {sampleDone} of {model.sample.length} done. These marks look safe, so test a few of them.
            {extra > 0 && ` You changed a sample mark, so the app added ${count(extra, 'more check')}.`}
          </p>
          {!nextFlagged && nextSample && <a className="btn btn-primary" href={reviewHref(nextSample)}>Check the sample</a>}
        </li>
        <li className={`card ${released ? 'tint' : ''}`}>
          <h2>{released ? `Released to ${pupils}` : `Release to ${pupils}`}</h2>
          <p>{released ? 'Pupils can see their marks and feedback now.' : model.readyToRelease ? 'Everything is checked. You can release the class set.' : 'Pupils see nothing until you release the class set.'}</p>
          {(released || model.readyToRelease) && <a className="btn btn-primary" href={href('teacher', 'release')}>{released ? 'See the record' : 'Go to release'}</a>}
        </li>
      </ol>
    </section>
  );
}

/** Keyboard users jump over the many cells. A plain "#id" link would change the route, so this moves focus. */
function SkipGrid() {
  return (
    <a className="t-skip" href={href('teacher')} onClick={(e) => { e.preventDefault(); document.getElementById('themes')?.focus(); }}>
      Skip the grid
    </a>
  );
}

const LEGEND = [['t-full', 'Full marks'], ['t-some', 'Some marks'], ['t-none', 'No marks'], ['t-blank', 'Blank'], ['t-open', 'Needs your decision (?)']] as const;

function Grid() {
  const { model } = useStore();
  // A paper with no marks has no place in the order, so it goes last.
  const rank = (id: string) => (model.handBack(id) ? model.maxTotal + 1 : model.total(id));
  const sorted = [...model.pupils].sort((a, b) => rank(a.id) - rank(b.id));
  const legend = model.markedPupils.length < model.pupils.length ? [...LEGEND, ['t-back', 'Too messy to mark (↩)'] as const] : LEGEND;
  return (
    <section className="card">
      <div className="row between">
        <h2>Every answer in the class</h2>
        <ul className="t-legend muted">
          {legend.map(([kind, label]) => <li key={kind}><span aria-hidden="true" className={`t-swatch ${kind}`} />{label}</li>)}
        </ul>
      </div>
      <div className="t-scroll" role="region" aria-label="Grid of answers" tabIndex={0}>
        <table className="t-grid">
          <thead>
            <tr>
              <td className="t-rowhead muted">Lowest to highest total</td>
              {sorted.map((p) => {
                const name = model.handBack(p.id) ? `${p.name}, too messy to mark` : `${p.name}, ${model.total(p.id)} of ${model.maxTotal}`;
                return (
                  <th key={p.id} scope="col">
                    <a href={href('teacher', 'pupils', p.id)} aria-label={name} title={name}>{p.name.split(' ').map((w) => w[0]).join('')}</a>
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {model.questions.map((q) => (
              <tr key={q.id}>
                <th scope="row" className="t-rowhead">
                  <a href={href('teacher', 'questions', q.id)}><strong>Q{q.number}</strong> <span className="t-title">{q.title}</span> <span className="muted">/{q.marks}</span></a>
                </th>
                {sorted.map((p) => {
                  const cell = look(model, model.answer(p.id, q.id));
                  const label = `${p.name}, Q${q.number}: ${cell.spoken}`;
                  return <td key={p.id}><a className={`t-cell ${cell.kind}`} href={answerHref(p.id, q.id)} aria-label={label} title={label}>{cell.text}</a></td>;
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function Themes() {
  const { model } = useStore();
  const [open, setOpen] = useState<Theme | null>(null);
  const themes = model.themes;
  const most = themes[0]?.pupils.length ?? 1;
  return (
    <section>
      <h2 id="themes" tabIndex={-1}>Themes in the mistakes</h2>
      <p className="muted">Choose a theme to see the pupils.</p>
      <div className="t-themes">
        {themes.map((t) => (
          <div key={t.code} className="t-theme">
            <button aria-expanded={open === t.code} onClick={() => setOpen(open === t.code ? null : t.code)}>
              <span className="t-theme-name">{t.name}</span>
              <span aria-hidden="true" className="t-bar t-bar-theme"><span style={{ width: `${(t.pupils.length / most) * 100}%` }} /></span>
              <strong className="t-theme-count">{count(t.pupils.length, 'pupil')}</strong>
            </button>
            {open === t.code && (
              <div className="t-chips">
                {t.pupils.map(({ pupil, questionIds }) => (
                  <a key={pupil.id} className="t-chip" href={answerHref(pupil.id, questionIds[0]!)}>
                    {pupil.name} ({questionIds.map((id) => `Q${model.question(id).number}`).join(', ')})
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
