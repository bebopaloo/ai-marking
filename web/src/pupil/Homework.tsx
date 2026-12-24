import { AnswerPage } from '../shared/AnswerPage';
import { keyOf } from '../shared/model';
import { href } from '../shared/route';
import { useStore } from '../shared/store';
import type { Pupil, ResultAnswer } from '../shared/types';

export function Homework({ pupil, questionId }: { pupil: Pupil; questionId: string | undefined }) {
  const { model } = useStore();
  const { questions } = model;
  const summary = model.results.pupils.find((p) => p.pupil.id === pupil.id)!.summary;
  // With no valid question in the address, show the first one to practise, or else the last one.
  const question = questions.find((q) => q.id === questionId)
    ?? questions.find((q) => model.needsPractice(model.answer(pupil.id, q.id)))
    ?? questions[questions.length - 1]!;
  const answer = model.answer(pupil.id, question.id);
  const practise = model.needsPractice(answer);
  const feedback = model.feedback(answer);
  const parts = [['What went well', feedback.went_well], ['What could be better', feedback.what_changed], ['A hint', feedback.hint]] as const;

  return (
    <>
      <div className="pupil-banner">
        <p className="pupil-total">
          <span className="display">{model.total(pupil.id)}</span> out of {model.maxTotal}
        </p>
        <div className="pupil-summary">
          <h1>{pupil.name.split(' ')[0]}, here is your {model.results.assignment.title.split(':')[0]} feedback</h1>
          <p><strong>You did well:</strong> {summary.did_well}</p>
          <p><strong>Work on next:</strong> {summary.work_on}</p>
        </div>
      </div>
      <nav className="pupil-strip" aria-label="My answers">
        {questions.map((q) => {
          const a = model.answer(pupil.id, q.id);
          const score = `${model.marks(a)}/${q.marks}`;
          return (
            <a key={q.id} className={model.isFull(a) ? 'full' : 'lost'} href={href('pupil', pupil.id, 'homework', q.id)}
              aria-current={q.id === question.id ? 'page' : undefined} aria-label={`Q${q.number}: ${score} marks`}>
              <strong>Q{q.number}</strong>
              <span>{score}{model.isFull(a) && ' ✓'}</span>
            </a>
          );
        })}
      </nav>
      <div className="columns">
        <section className="pupil-page" aria-label="My page">
          {/* The ring goes when there is nothing left to fix. */}
          <AnswerPage question={question} pupil={pupil} answer={practise ? answer : { ...answer, error_line: null }} note="Error starts here" />
        </section>
        <section className="pupil-feedback stack" aria-label="My feedback">
          {parts.map(([label, text]) => text && (
            <div key={label}>
              <h2>{label}</h2>
              <p>{text}</p>
            </div>
          ))}
          {practise && <Practice key={keyOf(pupil.id, question.id)} answer={answer} hasHint={!!feedback.hint} />}
        </section>
      </div>
    </>
  );
}

function Practice({ answer, hasHint }: { answer: ResultAnswer; hasHint: boolean }) {
  const { model, typePractice, checkPracticeAnswer } = useStore();
  const tried = model.session.practice[keyOf(answer.pupil_id, answer.question_id)];
  const messages = {
    correct: '✓ Correct. You fixed this one.',
    wrong: hasHint ? 'Not yet. Read the hint and try again.' : 'Not yet. Have another go.',
    empty: 'Type your answer first.',
  };
  return (
    <form className="card tint stack" onSubmit={(e) => { e.preventDefault(); checkPracticeAnswer(answer); }}>
      <h2>Your next step</h2>
      <p>{model.question(answer.question_id).practice.text}</p>
      <div className="row pupil-try">
        <label>
          Your answer
          <input value={tried?.value ?? ''} onChange={(e) => typePractice(answer, e.target.value)} autoComplete="off" />
        </label>
        <button className="btn btn-primary" type="submit">Check</button>
      </div>
      <p role="status" className={`pupil-result ${tried?.status ?? ''}`}>{tried?.status && messages[tried.status]}</p>
    </form>
  );
}
