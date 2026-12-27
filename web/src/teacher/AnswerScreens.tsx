import { useState } from 'react';
import { AnswerPage } from '../shared/AnswerPage';
import { keyOf } from '../shared/model';
import { parts, teacherHref } from '../shared/route';
import { useHomework } from '../shared/store';
import type { Feedback, FlagReason, ResultAnswer } from '../shared/types';
import { count, Heading, nextHref, sentence } from './common';
import { Queue } from './Queue';
import type { Back } from './TeacherApp';

const WHY: Record<FlagReason, string> = {
  runs_disagree: 'The two marking runs disagree',
  unreadable: 'The AI could not read part of the page',
  method_not_in_scheme: 'The method is not in the mark scheme',
};
const FIELDS: [keyof Feedback, string][] = [['went_well', 'What went well'], ['what_changed', 'What could be better'], ['hint', 'A hint']];

/** One flagged or sample answer, next to the list of things to check. */
export function ReviewScreen({ answer, place }: { answer: ResultAnswer; place: string }) {
  const { model } = useHomework();
  const current = keyOf(answer.pupil_id, answer.question_id);
  const { group, subject } = parts(model.name);
  return (
    <>
      <AnswerHeading answer={answer} place={place} back={{ href: teacherHref(group, subject), label: 'Back to the class' }} />
      <div className="columns">
        <Queue current={current} />
        <Page answer={answer} />
        <Panel key={current} answer={answer} inReview />
      </div>
    </>
  );
}

export function AnswerScreen({ answer, place, back }: { answer: ResultAnswer; place: string; back: Back }) {
  return (
    <>
      <AnswerHeading answer={answer} place={place} back={back} showMark />
      <div className="columns">
        <Page answer={answer} />
        <Panel key={keyOf(answer.pupil_id, answer.question_id)} answer={answer} />
      </div>
    </>
  );
}

function AnswerHeading({ answer, place, back, showMark }: { answer: ResultAnswer; place: string; back: Back; showMark?: boolean }) {
  const { model } = useHomework();
  const q = model.question(answer.question_id);
  const mark = model.needsDecision(answer) ? 'needs your decision' : `${model.marks(answer)} of ${q.marks}`;
  return (
    <Heading
      sub={`${place}. ${q.title}. ${showMark ? `Mark: ${mark}` : count(q.marks, 'mark')}.`}
      aside={<a className="btn" href={back.href}>{back.label}</a>}
    >
      {model.pupil(answer.pupil_id).name}, Question {q.number}
    </Heading>
  );
}

function Page({ answer }: { answer: ResultAnswer }) {
  const { model } = useHomework();
  const q = model.question(answer.question_id);
  const note = answer.flag?.reason === 'unreadable' ? 'Could not read' : answer.theme === 'no_working' ? 'No working' : 'Error starts here';
  return (
    <section aria-label="Pupil's page" className="t-page">
      <AnswerPage question={q} pupil={model.pupil(answer.pupil_id)} answer={answer} note={note} tags />
    </section>
  );
}

/** A long answer: what each marking run says about each scheme point, and where the pupil shows it. */
function PointList({ answer }: { answer: ResultAnswer }) {
  const { model } = useHomework();
  const runs = answer.run_awarded ?? [];
  return (
    <ul className="t-points">
      {model.question(answer.question_id).scheme.map((s) => {
        const said = runs.map((r) => r.includes(s.code));
        const line = answer.evidence?.find((e) => e.code === s.code)?.line;
        const same = said.every((x) => x === said[0]);
        const words = same ? `${said[0] ? (said.length === 1 ? 'The AI gives it' : 'Both AI runs give it') : said.length === 1 ? 'The AI does not give it' : 'No AI run gives it'}` : said.map((x, i) => `Run ${i + 1}: ${x ? 'yes' : 'no'}`).join('. ');
        return (
          <li key={s.code} className={said[0] ? 'got' : undefined}>
            <b>{s.code}</b>
            <div>{s.text}<div className={same ? 'muted' : 't-split'}>{words}{line ? `, line ${line}` : ''}.</div></div>
          </li>
        );
      })}
    </ul>
  );
}

function Panel({ answer, inReview }: { answer: ResultAnswer; inReview?: boolean }) {
  const { model, decide, edit } = useHomework();
  const q = model.question(answer.question_id);
  const [picked, setPicked] = useState<number | null>(null);
  const [editing, setEditing] = useState(false);
  // No mark is preselected when the runs disagree: the teacher chooses.
  const standing = model.isDecided(answer) || answer.flag?.reason !== 'runs_disagree' ? model.marks(answer) : null;
  const pick = picked ?? standing;
  const feedback = model.feedback(answer);
  const inSample = model.sample.includes(answer);
  const extra = model.sample.length - model.baseSample.length;
  const [first, ...rest] = answer.run_marks;
  const agree = rest.every((m) => m === first);

  const choose = (n: number) => (inReview ? setPicked(n) : decide(answer, n));
  const confirm = () => {
    if (pick === null) return;
    decide(answer, pick);
    const after = model.with({ decisions: { ...model.session.decisions, [keyOf(answer.pupil_id, answer.question_id)]: pick } });
    window.location.hash = nextHref(after);
  };

  return (
    <section aria-label="Mark and feedback" className="t-panel">
      {answer.flag ? (
        <div className="card alert"><strong>{WHY[answer.flag.reason]}</strong><p>{answer.flag.detail}</p></div>
      ) : inSample && (
        <div className="card tint">
          <strong>Random sample</strong>
          <p>
            {agree && 'Both marking runs agree. '}The app chose this answer at random, so that you can test the AI.
            {extra > 0 && ` You changed a sample mark, so the app added ${count(extra, 'more check')}.`}
          </p>
        </div>
      )}
      <div>
        <div className="row between">
          <h2>Mark</h2>
          <span className="muted">{agree ? `${answer.run_marks.length === 1 ? 'AI mark' : 'Both AI runs'}: ${first}` : answer.run_marks.map((m, i) => `Run ${i + 1}: ${m}.`).join(' ')}</span>
        </div>
        <div role="group" aria-label="Choose the mark" className="row t-marks">
          {Array.from({ length: q.marks + 1 }, (_, n) => (
            <button key={n} aria-pressed={pick === n} onClick={() => choose(n)}>{n}</button>
          ))}
        </div>
      </div>
      <div>
        <h2>Mark scheme</h2>
        {answer.evidence?.length ? <PointList answer={answer} /> : <ul>{q.scheme.map((s) => <li key={s.code}>{count(s.marks, 'mark')}: {s.text}</li>)}</ul>}
        <p className="muted">Correct answer: {sentence(q.answer)} Pupils do not see this.</p>
        <h3>Worked answer</h3>
        <ol className="t-worked">{q.worked.map((line, i) => <li key={i}>{line}</li>)}</ol>
      </div>
      <div>
        <div className="row between">
          <h2>Feedback for the pupil</h2>
          <button className="t-link" onClick={() => setEditing(!editing)}>{editing ? 'Done' : 'Edit'}</button>
        </div>
        {FIELDS.map(([field, label]) =>
          editing ? (
            <label key={field} className="t-field">
              {label}
              <textarea rows={2} value={feedback[field] ?? ''} onChange={(e) => edit(answer, { [field]: e.target.value })} />
            </label>
          ) : feedback[field] ? (
            <div key={field} className="t-feedback"><h3>{label}</h3><p>{feedback[field]}</p></div>
          ) : null,
        )}
        {model.needsPractice(answer) && <div className="t-feedback"><h3>Your next step</h3><p>{q.practice.text}</p></div>}
      </div>
      {inReview && (
        <button className="btn btn-primary t-confirm" disabled={pick === null} onClick={confirm}>
          {pick === null ? 'Choose a mark first' : `Confirm ${pick} of ${q.marks}`}
        </button>
      )}
    </section>
  );
}
