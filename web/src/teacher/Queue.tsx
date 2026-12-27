import { keyOf } from '../shared/model';
import { checkHref } from '../shared/route';
import { useHomework } from '../shared/store';
import { answerName, count, useShowCurrent } from './common';

/** Everything that the teacher checks before the release. `current` is a pupil id, or a pupil id and a question id. */
export function Queue({ current }: { current: string }) {
  const { model } = useHomework();
  const queue = useShowCurrent(current);
  const extra = model.sample.length - model.baseSample.length;
  const papers = model.suggestedHandBacks;
  const groups = [['Flagged', model.flagged], ['Sample', model.sample]] as const;
  return (
    <nav aria-label="Answers to check" className="t-queue" ref={queue}>
      {papers.length > 0 && (
        <div>
          <h2 className="t-small">Too untidy, {papers.length - model.openHandBacks.length} of {papers.length}</h2>
          <ul>
            {papers.map(({ pupil }) => {
              const choice = model.choice(pupil.id);
              return (
                <li key={pupil.id}>
                  <a href={checkHref(model.name, pupil.id)} aria-current={pupil.id === current ? 'true' : undefined}>
                    {pupil.name}
                    <span className="muted">{choice === 'rewrite' ? 'Done: write it again' : choice === 'mark' ? 'Done: mark it' : 'To check'}</span>
                  </a>
                </li>
              );
            })}
          </ul>
        </div>
      )}
      {groups.map(([title, list]) => (
        <div key={title}>
          <h2 className="t-small">{title}, {model.doneCount(list)} of {list.length}</h2>
          <ul>
            {list.map((a) => {
              const k = keyOf(a.pupil_id, a.question_id);
              return (
                <li key={k}>
                  <a href={checkHref(model.name, a.pupil_id, a.question_id)} aria-current={k === current ? 'true' : undefined}>
                    {answerName(model, a)}
                    <span className="muted">{model.isDecided(a) ? `Done: ${model.marks(a)} of ${model.question(a.question_id).marks}` : 'To check'}</span>
                  </a>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
      {extra > 0 && <p role="status">You changed a sample mark, so the app added {count(extra, 'more check')}.</p>}
    </nav>
  );
}
