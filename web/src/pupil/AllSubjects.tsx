import { placeName } from '../shared/Evidence';
import { percent, type ClassView } from '../shared/model';
import { homeworkLabel, pupilHref } from '../shared/route';
import type { ClassData, ClassSubject } from '../shared/types';
import { SharedPatterns } from './Shared';

type Pupil = ClassData['pupils'][number];

/** The pupil's work in all the subjects. It shows released homework only. */
export function AllSubjects({ view, pupil }: { view: ClassView; pupil: Pupil }) {
  const open = view.homeworks().filter((h) => view.released(h.id)), total = view.total(pupil.id, open);
  const again = open.filter((h) => view.sentBack(pupil.id, h.id));
  const waiting = view.homeworks().filter((h) => !view.released(h.id));
  return (
    <>
      <div className="pupil-banner">
        <p className="pupil-total"><span className="display">{percent(total)}%</span> {total.marks} out of {total.of} marks</p>
        <div className="pupil-summary">
          <h1>{pupil.name.split(' ')[0]}, here is your work in all your subjects</h1>
          <p>Choose a subject to see your marks, your feedback and what to practise.</p>
        </div>
      </div>
      {again.map((h) => (
        <section key={h.id} className="card alert row between" aria-label="Write again">
          <p><strong>Please write {placeName(view, h.id)} again.</strong> We could not read enough of your page to mark it fairly.</p>
          <a className="btn btn-primary" href={pupilHref(pupil.id, h.id.replace(/-\d$/, ''), h.id)}>See what to do</a>
        </section>
      ))}
      {waiting.map((h) => <p key={h.id} className="muted">Your teacher is still checking {placeName(view, h.id)}.</p>)}
      <SharedPatterns view={view} pupil={pupil} />
      <section aria-labelledby="subjects">
        <h2 id="subjects">Your subjects</h2>
        <ul className="pupil-subjects">{view.subjects.map((s) => <Subject key={s.id} view={view} pupil={pupil} subject={s} />)}</ul>
      </section>
    </>
  );
}

function Subject({ view, pupil, subject }: { view: ClassView; pupil: Pupil; subject: ClassSubject }) {
  const marked = subject.homeworks.filter((h) => view.released(h.id) && !view.sentBack(pupil.id, h.id));
  const last = marked.at(-1), share = percent(view.total(pupil.id, marked));
  return (
    <li className="card stack">
      <div className="row between"><h3><a href={pupilHref(pupil.id, subject.id)}>{subject.name}</a></h3>{share !== null && <strong>{share}%</strong>}</div>
      {share !== null && <span className="pupil-bar" aria-hidden="true"><span style={{ width: `${share}%` }} /></span>}
      {last ? (
        <>
          {subject.homeworks.length > 1 && <p className="muted">From {homeworkLabel(last.id).toLowerCase()}</p>}
          <p><strong>You did well:</strong> {pupil.papers[last.id]!.did_well}</p>
          <p><strong>Work on next:</strong> {pupil.papers[last.id]!.work_on}</p>
        </>
      ) : <p>Your teacher is still checking this subject.</p>}
    </li>
  );
}
