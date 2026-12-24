import { href } from '../shared/route';
import { useStore } from '../shared/store';
import { answerHref, Heading, look, useShowCurrent } from './common';

export function PupilsScreen({ pupilId }: { pupilId?: string }) {
  const { model } = useStore();
  const result = model.results.pupils.find((p) => p.pupil.id === pupilId) ?? model.results.pupils[0];
  const list = useShowCurrent(result?.pupil.id ?? '');
  if (!result) return <Heading>Work by pupil</Heading>;
  const { pupil, summary } = result;
  return (
    <>
      <Heading>Work by pupil</Heading>
      <div className="columns">
        <nav aria-label="Pupils" className="t-list t-pupils" ref={list}>
          {model.pupils.map((p) => (
            <a key={p.id} href={href('teacher', 'pupils', p.id)} aria-current={p.id === pupil.id ? 'page' : undefined}>
              <span className="t-grow">{p.name}</span><strong>{model.total(p.id)}</strong>
            </a>
          ))}
        </nav>
        <section className="t-detail">
          <div className="row between">
            <h2 className="t-name">{pupil.name}</h2>
            <p><span className="display t-big">{model.total(pupil.id)}</span> of {model.maxTotal}</p>
          </div>
          <div className="t-summary">
            <div><h3>The pupil did well</h3><p>{summary.did_well}</p></div>
            <div><h3>The pupil works on next</h3><p>{summary.work_on}</p></div>
          </div>
          <p className="muted">The pupil sees these words after release. Only you see the learning pattern.</p>
          {summary.pattern && (
            <div className="card tint">
              <h3>Learning pattern</h3>
              <p>{summary.pattern.text}</p>
              <div className="t-chips">
                <span>Evidence:</span>
                {model.questions.filter((q) => summary.pattern!.question_ids.includes(q.id)).map((q) => (
                  <a key={q.id} className="t-chip" href={answerHref(pupil.id, q.id)}>Q{q.number}</a>
                ))}
              </div>
            </div>
          )}
          <div>
            <h3>Answers</h3>
            <div className="t-answers">
              {model.questions.map((q) => {
                const cell = look(model, model.answer(pupil.id, q.id));
                return (
                  <a key={q.id} className={cell.kind} href={answerHref(pupil.id, q.id)}>
                    <span><strong>Q{q.number}</strong> {q.title}</span><strong className="t-score">{cell.score}</strong>
                  </a>
                );
              })}
            </div>
          </div>
        </section>
      </div>
    </>
  );
}
