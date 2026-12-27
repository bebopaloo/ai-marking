import { SubjectTabs } from '../shared/Choose';
import { ALL, go, GROUPS, parts, pupilHref, useRoute } from '../shared/route';
import { useApp } from '../shared/store';
import { AllSubjects } from './AllSubjects';
import { OneSubject } from './OneSubject';
import './pupil.css';

/** Two views: the pupil's work in all the subjects, or in one subject. */
export function PupilApp() {
  const [, pupilId = '', inSubject, homework = '', questionId] = useRoute();
  const { classes, classOf } = useApp();
  // Unknown ids in the address fall back to the first pupil and all the subjects.
  const view = classOf(pupilId), pupil = view.pupil(pupilId) ?? view.pupils[0]!;
  const subject = view.subject(inSubject);
  const open = subject && view.homework(homework) && parts(homework).subject === subject.id ? homework : undefined;
  return (
    <>
      <div className="stack">
        <label className="choose">View as
          <select value={pupil.id} onChange={(e) => go(pupilHref(e.target.value, subject?.id))}>
            {GROUPS.map((g) => <optgroup key={g} label={`Class ${g}`}>{classes[g].pupils.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}</optgroup>)}
          </select>
        </label>
        <SubjectTabs view={view} subject={subject?.id ?? ALL} hrefOf={(s) => pupilHref(pupil.id, s)} />
      </div>
      {subject ? <OneSubject key={`${pupil.id}/${subject.id}`} view={view} pupil={pupil} subject={subject} homework={open} questionId={questionId} /> : <AllSubjects view={view} pupil={pupil} />}
    </>
  );
}
