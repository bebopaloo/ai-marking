import { useState } from 'react';
import { AnswerPage } from '../shared/AnswerPage';
import { ClassModel, keyOf } from '../shared/model';
import { go, href } from '../shared/route';
import { useStore } from '../shared/store';
import type { Feedback, FlagReason, ResultAnswer } from '../shared/types';
import { answerName, count, Heading, reviewHref, useShowCurrent } from './common';

const WHY: Record<FlagReason, string> = {
  runs_disagree: 'The two marking runs disagree',
  unreadable: 'The AI could not read part of the page',
  method_not_in_scheme: 'The method is not in the mark scheme',
};
const FIELDS: [keyof Feedback, string][] = [['went_well', 'What went well'], ['what_changed', 'Where it changed'], ['hint', 'A hint']];

/** The queue of flagged and sample answers, with the current answer. */
export function ReviewScreen({ answer }: { answer: ResultAnswer }) {
  const { model } = useStore();
  const current = keyOf(answer.pupil_id, answer.question_id);
  const queue = useShowCurrent(current);
  const extra = model.sample.length - model.baseSample.length;
  const groups = [['Flagged', model.flagged], ['Sample', model.sample]] as const;
  return (
    <>
      <AnswerHeading answer={answer} back={{ href: href('teacher'), label: 'Back to the class' }} />
      <div className="columns">
        <nav aria-label="Answers to check" className="t-queue" ref={queue}>
          {groups.map(([title, list]) => (
            <div key={title}>
              <h2 className="t-small">{title}, {model.doneCount(list)} of {list.length}</h2>
              <ul>
                {list.map((a) => {
                  const k = keyOf(a.pupil_id, a.question_id);
                  return (
                    <li key={k}>
                      <a href={reviewHref(a)} aria-current={k === current ? 'true' : undefined}>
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
        <Page answer={answer} />
        <Panel key={current} answer={answer} inReview />
      </div>
    </>
  );
}

export function AnswerScreen({ answer, back }: { answer: ResultAnswer; back: { href: string; label: string } }) {
  return (
    <>
      <AnswerHeading answer={answer} back={back} showMark />
      <div className="columns">
        <Page answer={answer} />
        <Panel key={keyOf(answer.pupil_id, answer.question_id)} answer={answer} />
      </div>
    </>
  );
}

function AnswerHeading({ answer, back, showMark }: { answer: ResultAnswer; back: { href: string; label: string }; showMark?: boolean }) {
  const { model } = useStore();
  const q = model.question(answer.question_id);
  const mark = model.needsDecision(answer) ? 'needs your decision' : `${model.marks(answer)} of ${q.marks}`;
  return (
    <Heading
      sub={`${q.topic}: ${q.title.toLowerCase()}. ${showMark ? `Mark: ${mark}` : count(q.marks, 'mark')}.`}
      aside={<a className="btn" href={back.href}>{back.label}</a>}
    >
      {model.pupil(answer.pupil_id).name}, Question {q.number}
    </Heading>
  );
}

function Page({ answer }: { answer: ResultAnswer }) {
  const { model } = useStore();
  const q = model.question(answer.question_id);
  const note = answer.flag?.reason === 'unreadable' ? 'Could not read' : answer.theme === 'no_working' ? 'No working' : 'Error starts here';
  return (
    <section aria-label="Pupil's page" className="t-page">
      {answer.crop && <p><strong>Q{q.number}</strong> {q.text}</p>}
      <AnswerPage question={q} pupil={model.pupil(answer.pupil_id)} answer={answer} note={note} />
    </section>
  );
}

function Panel({ answer, inReview }: { answer: ResultAnswer; inReview?: boolean }) {
  const { model, decide, edit } = useStore();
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
    const after = new ClassModel(model.results, { ...model.session, decisions: { ...model.session.decisions, [keyOf(answer.pupil_id, answer.question_id)]: pick } });
    const next = after.nextToCheck;
    if (next) go('teacher', 'review', next.pupil_id, next.question_id);
    else go('teacher', 'release');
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
          <span className="muted">{agree ? `Both AI runs: ${first}` : answer.run_marks.map((m, i) => `Run ${i + 1}: ${m}.`).join(' ')}</span>
        </div>
        <div role="group" aria-label="Choose the mark" className="row t-marks">
          {Array.from({ length: q.marks + 1 }, (_, n) => (
            <button key={n} aria-pressed={pick === n} onClick={() => choose(n)}>{n}</button>
          ))}
        </div>
      </div>
      <div>
        <h2>Mark scheme</h2>
        <ul>{q.scheme.map((s) => <li key={s.code}>{count(s.marks, 'mark')}: {s.text}</li>)}</ul>
        <p className="muted">Correct answer: {q.answer}. Pupils do not see this.</p>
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
