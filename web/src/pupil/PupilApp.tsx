import { Rewrite } from '../shared/Rewrite';
import { href, useRoute } from '../shared/route';
import { useStore } from '../shared/store';
import { Homework } from './Homework';
import { Plans } from './Plans';
import { ViewAs } from './ViewAs';
import './pupil.css';

export function PupilApp() {
  const [, pupilId, screenName, questionId] = useRoute();
  const { model } = useStore();
  // Unknown ids in the address fall back to the first pupil and the homework screen.
  const pupil = model.pupils.find((p) => p.id === pupilId) ?? model.pupils[0]!;
  const screen = screenName === 'plans' ? 'plans' : 'homework';
  const homework = model.results.assignment.title.split(':')[0]!;
  const viewAs = <ViewAs pupil={pupil} screen={screen} />;

  if (!model.session.released) {
    return (
      <>
        {viewAs}
        <div className="paper pupil-waiting">
          <div className="card stack">
            <h1>{model.results.assignment.teacher} is still checking {homework}</h1>
            <p>You will see your marks and feedback here when your teacher releases them.</p>
            <a className="btn" href={model.readyToRelease ? href('teacher', 'release') : href('teacher')}>Go to the teacher view to release it</a>
          </div>
        </div>
      </>
    );
  }
  if (model.handBack(pupil.id)) {
    return (
      <>
        {viewAs}
        <h1>{pupil.name.split(' ')[0]}, please write {homework} again</h1>
        <Rewrite model={model} pupil={pupil} />
      </>
    );
  }
  return (
    <>
      {viewAs}
      <nav className="tabs" aria-label="My screens">
        <a href={href('pupil', pupil.id, 'homework')} aria-current={screen === 'homework' ? 'page' : undefined}>{homework}</a>
        <a href={href('pupil', pupil.id, 'plans')} aria-current={screen === 'plans' ? 'page' : undefined}>My strengths and plans</a>
      </nav>
      {screen === 'plans' ? <Plans pupil={pupil} /> : <Homework pupil={pupil} questionId={questionId} />}
    </>
  );
}

