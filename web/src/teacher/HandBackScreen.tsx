import { ClassModel } from '../shared/model';
import { Rewrite } from '../shared/Rewrite';
import { href } from '../shared/route';
import { useStore } from '../shared/store';
import type { HandBack, Pupil } from '../shared/types';
import { Heading, nextHref } from './common';
import { Queue } from './Queue';

/** A paper that the AI could not read. The teacher asks for a tidier copy, or marks it as it is. */
export function HandBackScreen({ paper }: { paper: HandBack & { pupil: Pupil } }) {
  const { model, handBack } = useStore();
  const { pupil, reason } = paper;
  const choice = model.session.handBacks[pupil.id];
  const pages = model.questions.map((q) => ({ q, answer: model.answer(pupil.id, q.id) })).filter(({ answer }) => answer.crop && answer.transcription.length > 0);
  const choose = (next: 'rewrite' | 'mark') => {
    handBack(pupil.id, next);
    window.location.hash = nextHref(new ClassModel(model.results, { ...model.session, handBacks: { ...model.session.handBacks, [pupil.id]: next } }));
  };
  return (
    <>
      <Heading aside={<a className="btn" href={href('teacher')}>Back to the class</a>}>
        {pupil.name}: too messy to mark
      </Heading>
      <div className="columns">
        <Queue current={pupil.id} />
        <section aria-label="Pupil's page" className="t-page t-sheets" tabIndex={0}>
          {pages.map(({ q, answer }) => (
            <img key={q.id} src={`./data/${answer.crop}`} alt={`${pupil.name}'s answer to question ${q.number}. The AI read: ${answer.transcription.join('; ')}`} />
          ))}
        </section>
        <section aria-label="Your decision" className="t-panel">
          <div className="card alert">
            <strong>The AI suggests that {pupil.name.split(' ')[0]} writes this again</strong>
            <p>{reason}</p>
            <p>Marks on this page would be guesses, so none count until you decide.</p>
          </div>
          {choice && <p role="status">{choice === 'rewrite' ? 'You asked for a tidier copy.' : 'You chose to mark this copy.'} You can change your decision.</p>}
          <div className="row">
            <button className={choice === 'mark' ? 'btn' : 'btn btn-primary'} onClick={() => choose('rewrite')}>Ask for a tidier copy</button>
            <button className={choice === 'mark' ? 'btn btn-primary' : 'btn'} onClick={() => choose('mark')}>Mark it as it is</button>
          </div>
          <p className="muted">Some pupils find handwriting hard. If you mark this copy, the app asks you to check each answer that the AI could not read.</p>
          <div className="stack">
            <h2>What the pupil sees after release</h2>
            <div className="card"><Rewrite model={model} pupil={pupil} /></div>
          </div>
        </section>
      </div>
    </>
  );
}
