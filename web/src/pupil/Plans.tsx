import { keyOf } from '../shared/model';
import { href } from '../shared/route';
import { useStore } from '../shared/store';
import type { Pupil, Question } from '../shared/types';

export function Plans({ pupil }: { pupil: Pupil }) {
  const { model } = useStore();
  const answerTo = (q: Question) => model.answer(pupil.id, q.id);

  const strengths = [...new Set(model.questions.map((q) => q.topic))]
    .map((topic) => ({ topic, questions: model.questions.filter((q) => q.topic === topic && model.isFull(answerTo(q))) }))
    .filter((s) => s.questions.length > 0);

  // One plan for each mistake theme. A lost mark with no known theme still gets a plan.
  const plans = new Map<string, { name: string; plan: string; questions: Question[] }>();
  for (const q of model.questions.filter((x) => model.needsPractice(answerTo(x)))) {
    const code = model.themeOf(answerTo(q));
    const theme = model.results.themes.find((t) => t.code === code) ?? { code: 'other', name: 'More practice', plan: 'Read your feedback, then try the practice question.' };
    const entry = plans.get(theme.code) ?? { name: theme.name, plan: theme.plan, questions: [] };
    plans.set(theme.code, { ...entry, questions: [...entry.questions, q] });
  }

  return (
    <>
      <h1>{pupil.name.split(' ')[0]}'s strengths and plans</h1>
      <div className="columns">
        <section className="pupil-half">
          <h2>What you do well</h2>
          {strengths.length === 0 && <p className="pupil-item">Your strengths will show here as you get full marks. Your plans are the way there.</p>}
          {strengths.map(({ topic, questions }) => (
            <div key={topic} className="pupil-item">
              <h3>{topic}</h3>
              <ul>
                {questions.map((q) => (
                  <li key={q.id}>
                    <a href={href('pupil', pupil.id, 'homework', q.id)}>
                      <strong>Q{q.number}</strong> <span>{model.feedback(answerTo(q)).went_well || q.title}</span>
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
        <section className="pupil-half">
          <h2>Your plans</h2>
          {plans.size === 0 && <p className="pupil-item">You have no mistakes to fix in this homework. Ask {model.results.assignment.teacher} for a harder problem.</p>}
          {[...plans].map(([code, { name, plan, questions }]) => (
            <div key={code} className="pupil-item stack">
              <h3>{name}</h3>
              <p>{plan}</p>
              <div className="row">
                <span>Practise with</span>
                {questions.map((q) => {
                  const done = model.session.practice[keyOf(pupil.id, q.id)]?.status === 'correct';
                  return (
                    <a key={q.id} className={done ? 'btn btn-primary' : 'btn'} href={href('pupil', pupil.id, 'homework', q.id)}>
                      Q{q.number}{done && ' ✓ done'}
                    </a>
                  );
                })}
              </div>
            </div>
          ))}
        </section>
      </div>
    </>
  );
}
