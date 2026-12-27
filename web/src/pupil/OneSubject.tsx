import { AnswerPage } from '../shared/AnswerPage';
import { keyOf, percent, type ClassModel, type ClassView } from '../shared/model';
import { homeworkLabel, pupilHref } from '../shared/route';
import { Rewrite } from '../shared/Rewrite';
import { HomeworkProvider, useHomework, useHomeworks } from '../shared/store';
import type { ClassData, ClassSubject, ResultAnswer } from '../shared/types';
import { SharedPatterns } from './Shared';

type Pupil = ClassData['pupils'][number];
interface Item { model: ClassModel; answer: ResultAnswer }

/** The pupil's work in one subject, with all its released homeworks together. */
export function OneSubject({ view, pupil, subject, homework, questionId }: { view: ClassView; pupil: Pupil; subject: ClassSubject; homework?: string; questionId?: string }) {
  const { models, error } = useHomeworks(subject.homeworks.map((h) => h.id));
  if (error) return <><h1>{subject.name}</h1><p>Your homework did not load. Reload the page. ({error})</p></>;
  if (!models) return <h1>{subject.name}</h1>;
  const open = models.filter((m) => m.session.released), marked = open.filter((m) => !m.handBack(pupil.id)), again = open.filter((m) => m.handBack(pupil.id));
  const waiting = models.filter((m) => !m.session.released);
  const total = view.total(pupil.id, marked.map((m) => view.homework(m.name)!)), last = marked.at(-1);
  const items: Item[] = marked.flatMap((model) => model.questions.map((q) => ({ model, answer: model.answer(pupil.id, q.id) })));
  // With no valid question in the address, show the first one to practise in the newest homework.
  const chosen = items.find((x) => x.model.name === homework && x.answer.question_id === questionId)
    ?? items.filter((x) => x.model === last).find((x) => x.model.needsPractice(x.answer)) ?? items.at(-1);
  return (
    <>
      <div className="pupil-banner">
        {last && <p className="pupil-total"><span className="display">{percent(total)}%</span> {total.marks} out of {total.of} marks</p>}
        <div className="pupil-summary">
          <h1>{pupil.name.split(' ')[0]}, here is your {subject.name} feedback</h1>
          {last ? <><p><strong>You did well:</strong> {pupil.papers[last.name]!.did_well}</p><p><strong>Work on next:</strong> {pupil.papers[last.name]!.work_on}</p></>
            : <p>You will see your marks and feedback here when your teacher releases them.</p>}
        </div>
      </div>
      {waiting.map((m) => <p key={m.name} className="card">{m.results.assignment.teacher} is still checking {subject.homeworks.length > 1 ? homeworkLabel(m.name).toLowerCase() : 'this homework'}. You will see it here when it is ready.</p>)}
      {again.map((m) => (
        <section key={m.name} className="card stack" aria-label={`Write ${homeworkLabel(m.name).toLowerCase()} again`}>
          <h2>Please write {homeworkLabel(m.name).toLowerCase()} again</h2>
          <Rewrite model={m} pupil={pupil} />
        </section>
      ))}
      {chosen && (
        <>
          <section className="stack" aria-label="My answers">
            {marked.map((m) => (
              <div key={m.name}>
                <p className="pupil-homework"><strong>{m.results.assignment.title}</strong> <span className="muted">{m.total(pupil.id)} out of {m.maxTotal}</span></p>
                <nav className="pupil-strip" aria-label={homeworkLabel(m.name)}>
                  {m.questions.map((q) => {
                    const a = m.answer(pupil.id, q.id), score = `${m.marks(a)}/${q.marks}`;
                    return (
                      <a key={q.id} className={m.isFull(a) ? 'full' : 'lost'} href={pupilHref(pupil.id, subject.id, m.name, q.id)} aria-current={a === chosen.answer ? 'page' : undefined} aria-label={`Q${q.number}: ${score} marks`}>
                        <strong>Q{q.number}</strong><span>{score}{m.isFull(a) && ' ✓'}</span>
                      </a>
                    );
                  })}
                </nav>
              </div>
            ))}
          </section>
          <HomeworkProvider model={chosen.model}><OneAnswer key={`${chosen.model.name}/${chosen.answer.question_id}`} answer={chosen.answer} /></HomeworkProvider>
        </>
      )}
      <SharedPatterns view={view} pupil={pupil} subject={subject.id} />
      {last && <Plans pupil={pupil} subject={subject.id} items={items} teacher={last.results.assignment.teacher} />}
    </>
  );
}

function OneAnswer({ answer }: { answer: ResultAnswer }) {
  const { model } = useHomework();
  const question = model.question(answer.question_id), practise = model.needsPractice(answer), feedback = model.feedback(answer);
  const texts = [['What went well', feedback.went_well], ['What could be better', feedback.what_changed], ['A hint', feedback.hint]] as const;
  return (
    <div className="columns">
      <section className="pupil-page" aria-label="My page">
        {/* The ring goes when there is nothing left to fix. */}
        <AnswerPage question={question} pupil={model.pupil(answer.pupil_id)} answer={practise ? answer : { ...answer, error_line: null }} note="Look at this line again" />
      </section>
      <section className="pupil-feedback stack" aria-label="My feedback">
        {texts.map(([label, text]) => text && <div key={label}><h2>{label}</h2><p>{text}</p></div>)}
        {practise && <Practice answer={answer} hasHint={!!feedback.hint} />}
      </section>
    </div>
  );
}

function Practice({ answer, hasHint }: { answer: ResultAnswer; hasHint: boolean }) {
  const { model, typePractice, checkPracticeAnswer } = useHomework();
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

/** What to practise, one plan for each kind of mistake, and what goes well. */
function Plans({ pupil, subject, items, teacher }: { pupil: Pupil; subject: string; items: Item[]; teacher: string }) {
  const many = new Set(items.map((x) => x.model.name)).size > 1;
  const name = ({ model, answer }: Item) => `${many ? `${homeworkLabel(model.name)}, ` : ''}Q${model.question(answer.question_id).number}`;
  const href = ({ model, answer }: Item) => pupilHref(pupil.id, subject, model.name, answer.question_id);
  const plans = new Map<string, { name: string; plan: string; items: Item[] }>();
  for (const x of items.filter((i) => i.model.needsPractice(i.answer))) {
    const code = x.model.themeOf(x.answer);
    const theme = x.model.results.themes.find((t) => t.code === code) ?? { code: 'other', name: 'More practice', plan: 'Read your feedback, then try the practice question.' };
    plans.set(theme.code, { name: theme.name, plan: theme.plan, items: [...(plans.get(theme.code)?.items ?? []), x] });
  }
  const strong = items.filter((x) => !x.model.needsPractice(x.answer) && x.model.feedback(x.answer).went_well).reverse().slice(0, 5);
  return (
    <div className="columns">
      <section className="pupil-half" aria-labelledby="plans">
        <h2 id="plans">Your plans</h2>
        {plans.size === 0 && <p className="pupil-item">You have no mistakes to fix here. Ask {teacher} for a harder problem.</p>}
        {[...plans.values()].sort((a, b) => b.items.length - a.items.length).map((p) => (
          <div key={p.name} className="pupil-item stack">
            <h3>{p.name}</h3>
            <p>{p.plan}</p>
            <div className="row">
              <span>Practise with</span>
              {p.items.map((x) => {
                const done = x.model.session.practice[keyOf(pupil.id, x.answer.question_id)]?.status === 'correct';
                return <a key={name(x)} className={done ? 'btn btn-primary' : 'btn'} href={href(x)}>{name(x)}{done && ' ✓ done'}</a>;
              })}
            </div>
          </div>
        ))}
      </section>
      <section className="pupil-half" aria-labelledby="well">
        <h2 id="well">What you do well</h2>
        {strong.length === 0 && <p className="pupil-item">Your strengths will show here as you get full marks. Your plans are the way there.</p>}
        {strong.length > 0 && <ul className="pupil-item">{strong.map((x) => <li key={name(x)}><a href={href(x)}><strong>{name(x)}</strong> <span>{x.model.feedback(x.answer).went_well}</span></a></li>)}</ul>}
      </section>
    </div>
  );
}
