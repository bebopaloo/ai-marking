import { parts, pupilHref, teacherHref } from '../shared/route';
import { useHomework } from '../shared/store';
import { answerName, count, Heading, nextHref } from './common';

export function ReleaseScreen({ place }: { place: string }) {
  const { model, release } = useHomework();
  const { released } = model.session;
  const { group, subject } = parts(model.name);
  const ready = model.readyToRelease;
  const { teacher } = model.results.assignment;
  const pupils = count(model.pupils.length, 'pupil');
  // On a runs_disagree answer there was no single AI mark, so the decision is not a change.
  const changes = model.changed.filter((a) => a.flag?.reason !== 'runs_disagree');
  const again = model.pupils.length - model.markedPupils.length;
  const suggested = model.suggestedHandBacks.length;
  const seen = count(model.markedPupils.length, 'pupil');
  const rewrite = again ? ` ${count(again, 'pupil')} ${released ? (again === 1 ? 'sees' : 'see') : 'will see'} a request to write the homework again.` : '';
  const facts = [
    ...(suggested ? [['Untidy papers decided', `${suggested - model.openHandBacks.length} of ${suggested}`], ['Papers to write again', String(again)]] : []),
    ['Flagged answers decided', `${model.doneCount(model.flagged)} of ${model.flagged.length}`],
    ['Sample answers checked', `${model.doneCount(model.sample)} of ${model.sample.length}`],
    ['AI marks changed by you', String(changes.length)],
    ['Feedback comments edited', String(Object.keys(model.session.edits).length)],
    [released ? 'Released by' : 'Release will be recorded as', teacher],
  ];
  return (
    <div className="t-release">
      <Heading sub={`${place}.`}>{released ? 'Feedback released' : ready ? 'Ready to release' : 'Not ready to release'}</Heading>
      <p role="status">
        {released ? `${seen} can now see their marks, hints and next steps.${rewrite}` : ready ? `You checked every flagged answer and the sample. Pupils will see marks, hints and next steps. They will not see the correct answers.${rewrite}` : `Finish ${model.openHandBacks.length ? 'the untidy papers, ' : ''}the flagged answers and the sample first.`}
      </p>
      <dl className="card t-facts">
        {facts.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}
      </dl>
      {changes.length > 0 && (
        <div>
          <h2>What you changed</h2>
          <ul>{changes.map((a) => <li key={`${a.pupil_id}/${a.question_id}`}>{answerName(model, a)}: {a.suggested_marks} changed to {model.marks(a)}</li>)}</ul>
        </div>
      )}
      <div className="row">
        {released ? <a className="btn btn-primary" href={pupilHref((model.markedPupils[0] ?? model.pupils[0]!).id, subject, model.name)}>See what pupils see</a>
          : !ready ? <a className="btn btn-primary" href={nextHref(model)}>Continue the review</a>
            : <button className="btn btn-primary" onClick={release}>Release to {pupils}</button>}
        <a className="btn" href={teacherHref(group, subject)}>Back to the class</a>
      </div>
    </div>
  );
}
