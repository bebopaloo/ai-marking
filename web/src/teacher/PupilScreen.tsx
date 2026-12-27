import { Evidence, placeName } from '../shared/Evidence';
import { percent, type Cell, type ClassView } from '../shared/model';
import { answerHref, checkHref, homeworkLabel, parts, pupilHref, teacherHref } from '../shared/route';
import type { ClassData, ClassSubject } from '../shared/types';
import { count, Heading, Legend, look } from './common';
import { Pattern } from './Pattern';

type Pupil = ClassData['pupils'][number];

/** One pupil in all the subjects, or in one subject. */
export function PupilScreen({ view, pupil, subject }: { view: ClassView; pupil: Pupil; subject?: ClassSubject }) {
  const homeworks = view.homeworks(subject?.id), total = view.total(pupil.id, homeworks);
  const claims = pupil.claims.filter((c) => !subject || c.subjects.includes(subject.id));
  return (
    <>
      <Heading
        sub={<>Class {view.group}. {subject ? `${subject.teacher}. ` : ''}<a href={pupilHref(pupil.id, subject?.id)}>See what {pupil.name.split(' ')[0]} sees</a></>}
        aside={<p><span className="display t-big">{percent(total)}%</span> <span className="muted">{total.marks} of {total.of} marks</span></p>}
      >
        {pupil.name} in {subject ? subject.name : 'all subjects'}
      </Heading>
      <section className="stack" aria-label="Patterns">
        <h2>{subject ? `Patterns that show in ${subject.name}` : 'Patterns across the subjects'}</h2>
        {claims.length === 0 && <p className="card">{subject && pupil.claims.length ? 'The pattern of this pupil does not show in this subject.' : 'No habit of this pupil stands out from the class.'}</p>}
        {claims.map((c, i) => subject ? (
          <article key={c.id} className="card stack" aria-label={c.title}>
            <h3 className="t-claim">{c.title}</h3>
            <Evidence view={view} pupil={pupil} evidence={c.evidence.filter((e) => parts(e.subject).subject === subject.id)} hrefOf={(e) => answerHref(e.subject, pupil.id, e.question_id)} notes first={2} />
            <p>{c.subjects.length > 1 ? <a href={teacherHref(view.group, 'all', pupil.id)}>See this pattern in {count(c.subjects.length, 'subject')}</a> : <a href={teacherHref(view.group, 'all', pupil.id)}>See the pattern, and share it with the pupil</a>}</p>
          </article>
        ) : <Pattern key={c.id} view={view} claim={c} pupil={pupil} mark={i + 1} />)}
      </section>
      {subject ? homeworks.map((h) => <OneHomework key={h.id} view={view} pupil={pupil} homework={h.id} />) : <AllAnswers view={view} pupil={pupil} />}
    </>
  );
}

function OneHomework({ view, pupil, homework }: { view: ClassView; pupil: Pupil; homework: string }) {
  const h = view.homework(homework)!, paper = pupil.papers[homework]!, total = view.total(pupil.id, [h]);
  const asked = view.session(homework).handBacks[pupil.id] === 'rewrite' || view.released(homework);
  if (view.sentBack(pupil.id, homework)) return (
    <section className="card alert stack" aria-label={homeworkLabel(homework)}>
      <h2>{h.title}</h2>
      <p>This paper is too untidy to mark, so it has no marks. {asked ? 'You asked for a tidier copy.' : 'The AI suggests that the pupil writes it again.'}</p>
      <div className="row"><a className="btn btn-primary" href={checkHref(homework, pupil.id)}>Look at the paper</a></div>
    </section>
  );
  return (
    <section className="card stack" aria-label={homeworkLabel(homework)}>
      <div className="row between"><h2>{h.title}</h2><p><strong>{total.marks} of {total.of}</strong>{!view.released(homework) && <span className="muted"> Not released yet</span>}</p></div>
      <div className="t-summary">
        <div><h3>Did well</h3><p>{paper.did_well}</p></div>
        <div><h3>Works on next</h3><p>{paper.work_on}</p></div>
        {paper.pattern && <div><h3>In this homework, for you only</h3><p>{paper.pattern}</p></div>}
      </div>
      <div className="t-answers">
        {view.cells(pupil.id, [h]).map((c) => {
          const cell = look(c);
          return <a key={c.questionId} className={cell.kind} href={answerHref(homework, pupil.id, c.questionId)}><span><strong>Q{c.questionId.slice(1)}</strong> {c.title}</span><strong className="t-score">{c.open ? 'Decide' : `${c.marks} of ${c.of}`}</strong></a>;
        })}
      </div>
    </section>
  );
}

/** Every answer of the pupil. A coloured number says which pattern the answer shows. */
function AllAnswers({ view, pupil }: { view: ClassView; pupil: Pupil }) {
  const columns = view.subjects[0]!.homeworks;
  const claimOf = (c: Cell) => pupil.claims.findIndex((x) => x.evidence.some((e) => e.subject === c.homework && e.question_id === c.questionId)) + 1;
  return (
    <section className="card" aria-labelledby="answers">
      <div className="row between"><h2 id="answers">Marks in each subject</h2><Legend cells={view.cells(pupil.id, view.homeworks())} /></div>
      {pupil.claims.length > 0 && <p className="muted">A small number says that the answer shows the pattern with that number.</p>}
      <div className="t-scroll" role="region" aria-label="Grid of answers" tabIndex={0}>
        <table className={columns.length > 1 ? 't-grid' : 't-grid t-grid-one'}>
          <thead>
            {columns.length > 1 && <tr><td className="t-rowhead" /><td className="t-total" />{columns.map((h) => <th key={h.id} scope="colgroup" colSpan={6} className="t-first">{homeworkLabel(h.id)}</th>)}</tr>}
            <tr><th scope="col" className="t-rowhead">Subject</th><th scope="col" className="t-total">Total</th>{columns.map((h) => h.questions.map((q, i) => <th key={`${h.id}/${q.id}`} scope="col" className={i ? undefined : 't-first'}>Q{i + 1}</th>))}</tr>
          </thead>
          <tbody>{view.subjects.map((s) => (
            <tr key={s.id}>
              <th scope="row" className="t-rowhead"><a href={teacherHref(view.group, s.id, pupil.id)}>{s.name}</a></th>
              <td className="t-total"><strong>{percent(view.total(pupil.id, s.homeworks))}%</strong></td>
              {view.cells(pupil.id, s.homeworks).map((c) => {
                const cell = look(c), claim = c.sentBack ? 0 : claimOf(c), name = c.theme && !c.sentBack ? view.data.themes[c.theme] : null;
                const label = `${placeName(view, c.homework)}, question ${c.questionId.slice(1)}: ${cell.spoken}${name ? `, ${name}` : ''}${claim ? `, shows pattern ${claim}` : ''}`;
                return <td key={`${c.homework}/${c.questionId}`} className={c.questionId === 'q1' ? 't-first' : undefined}><a className={`t-cell ${cell.kind}`} href={answerHref(c.homework, pupil.id, c.questionId)} aria-label={label} title={label}>{cell.text}{claim > 0 && <sup>{claim}</sup>}</a></td>;
              })}
            </tr>
          ))}</tbody>
        </table>
      </div>
    </section>
  );
}
