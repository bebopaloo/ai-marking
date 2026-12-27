import { AnswerPage } from '../shared/AnswerPage';
import { answerHref, questionHref } from '../shared/route';
import { useHomework } from '../shared/store';
import { count, Heading, sentence } from './common';

/** One question: how the class did, and an example of each kind of mistake. */
export function QuestionScreen({ questionId, place, back }: { questionId?: string; place: string; back: string }) {
  const { model } = useHomework();
  const question = model.questions.find((q) => q.id === questionId) ?? model.questions[0]!;
  const full = model.markedPupils.filter((p) => model.isFull(model.answer(p.id, question.id))).length;
  const groups = model.themes
    .map((t) => ({ ...t, pupils: t.pupils.filter((x) => x.questionIds.includes(question.id)).map((x) => x.pupil) }))
    .filter((t) => t.pupils.length > 0)
    .sort((a, b) => b.pupils.length - a.pupils.length);
  return (
    <>
      <Heading sub="The percentage is the share of the marks that the class got." aside={<a className="btn" href={back}>Back to the class</a>}>{place}, by question</Heading>
      <div className="columns">
        <nav aria-label="Questions" className="t-list t-questions">
          {model.questions.map((q) => {
            const share = `${Math.round(model.share(q.id) * 100)}%`;
            return (
              <a key={q.id} href={questionHref(model.name, q.id)} aria-current={q.id === question.id ? 'page' : undefined}>
                <strong>Q{q.number}</strong>
                <span className="t-grow">{q.title}</span>
                <span aria-hidden="true" className="t-bar t-bar-share"><span style={{ width: share }} /></span>
                <span className="t-share">{share}</span>
              </a>
            );
          })}
        </nav>
        <section className="t-detail">
          <h2 className="t-question"><strong>Q{question.number}</strong> {question.text}</h2>
          <p className="muted">Correct answer: {sentence(question.answer)} {full} of {count(model.markedPupils.length, 'marked paper')} got full marks.</p>
          {groups.length === 0 && <p>{full === model.markedPupils.length ? 'No pupil lost marks on this question.' : 'No common mistake is recorded for this question.'}</p>}
          {groups.map((g) => {
            const example = model.answer(g.pupils[0]!.id, question.id);
            const change = model.feedback(example).what_changed;
            return (
              <div key={g.code} className="card t-group">
                <div className="t-example"><AnswerPage question={question} pupil={g.pupils[0]!} answer={example} small /></div>
                <div className="t-example">
                  <h3>{g.name}: {count(g.pupils.length, 'pupil')}</h3>
                  <p>{g.code === 'blank' ? 'These pupils did not start the question.' : g.code === 'no_working' ? 'The page shows an answer only.' : change && `The pupil reads: ${change}`}</p>
                  <div className="t-chips">{g.pupils.map((p) => <a key={p.id} className="t-chip" href={answerHref(model.name, p.id, question.id)}>{p.name}</a>)}</div>
                </div>
              </div>
            );
          })}
        </section>
      </div>
    </>
  );
}
