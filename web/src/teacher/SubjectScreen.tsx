import { where } from '../shared/Evidence';
import { percent, type ClassView } from '../shared/model';
import { answerHref, homeworkLabel, questionHref, releaseHref, teacherHref } from '../shared/route';
import type { ClassSubject } from '../shared/types';
import { Waiting } from './ClassScreen';
import { count, Heading, Legend, look } from './common';
import { Mistakes } from './Mistakes';

/** One class in one subject, with all its homeworks side by side. */
export function SubjectScreen({ view, subject }: { view: ClassView; subject: ClassSubject }) {
  const { homeworks } = subject;
  const rows = [...view.pupils].sort((a, b) => (percent(view.total(a.id, homeworks)) ?? 0) - (percent(view.total(b.id, homeworks)) ?? 0));
  const cells = rows.flatMap((p) => view.cells(p.id, homeworks));
  const share = (homework: string, questionId: string) => {
    const got = cells.filter((c) => c.homework === homework && c.questionId === questionId && !c.sentBack);
    return percent({ marks: got.reduce((n, c) => n + c.marks, 0), of: got.reduce((n, c) => n + c.of, 0) });
  };
  const patterns = view.pupils.flatMap((p) => p.claims.filter((c) => c.subjects.includes(subject.id)).map((claim) => ({ pupil: p, claim })));
  return (
    <>
      <Heading
        sub={`${subject.teacher}. ${count(view.pupils.length, 'pupil')}, ${count(homeworks.length, 'homework')}.`}
        aside={<p><span className="display t-big">{percent(view.classTotal(homeworks))}%</span> <span className="muted">of the marks</span></p>}
      >
        {subject.name}, class {view.group}
      </Heading>
      {homeworks.filter((h) => !view.released(h.id)).map((h) => <Waiting key={h.id} view={view} homework={h.id} />)}
      <ul className="t-homeworks">
        {homeworks.map((h) => (
          <li key={h.id} className="card">
            <h2>{h.title}</h2>
            <p><strong>{percent(view.classTotal([h]))}%</strong> of the marks</p>
            {view.released(h.id) ? <a href={releaseHref(h.id)}>Released to the pupils</a> : <span className="muted">Not released yet</span>}
          </li>
        ))}
      </ul>
      <section className="card" aria-labelledby="answers">
        <div className="row between"><h2 id="answers">Every answer in the class</h2><Legend cells={cells} /></div>
        <div className="t-scroll" role="region" aria-label="Grid of answers" tabIndex={0}>
          <table className={homeworks.length > 1 ? 't-grid' : 't-grid t-grid-one'}>
            <thead>
              {homeworks.length > 1 && <tr><td className="t-rowhead" /><td className="t-total" />{homeworks.map((h) => <th key={h.id} scope="colgroup" colSpan={h.questions.length} className="t-first">{homeworkLabel(h.id)}</th>)}</tr>}
              <tr>
                <td className="t-rowhead muted">Lowest to highest total</td><th scope="col" className="t-total">Total</th>
                {homeworks.map((h) => h.questions.map((q, i) => <th key={`${h.id}/${q.id}`} scope="col" className={i ? undefined : 't-first'}><a href={questionHref(h.id, q.id)} aria-label={`${homeworkLabel(h.id)}, question ${i + 1}: ${q.title}`} title={q.title}>Q{i + 1}</a></th>))}
              </tr>
            </thead>
            <tbody>{rows.map((p) => (
              <tr key={p.id}>
                <th scope="row" className="t-rowhead"><a href={teacherHref(view.group, subject.id, p.id)}>{p.name}</a></th>
                <td className="t-total"><strong>{percent(view.total(p.id, homeworks))}%</strong></td>
                {view.cells(p.id, homeworks).map((c) => {
                  const cell = look(c), label = `${p.name}, ${homeworkLabel(c.homework)}, Q${c.questionId.slice(1)}: ${cell.spoken}`;
                  return <td key={`${c.homework}/${c.questionId}`} className={c.questionId === 'q1' ? 't-first' : undefined}><a className={`t-cell ${cell.kind}`} href={answerHref(c.homework, p.id, c.questionId)} aria-label={label} title={label}>{cell.text}</a></td>;
                })}
              </tr>
            ))}</tbody>
            <tfoot><tr>
              <th scope="row" className="t-rowhead">Class, % of the marks</th><td className="t-total" />
              {homeworks.map((h) => h.questions.map((q, i) => <td key={`${h.id}/${q.id}`} className={i ? undefined : 't-first'}>{share(h.id, q.id)}</td>))}
            </tr></tfoot>
          </table>
        </div>
      </section>
      {patterns.length > 0 && (
        <section className="card" aria-labelledby="patterns">
          <h2 id="patterns">Patterns that show in {subject.name}</h2>
          <ul className="t-patterns">
            {patterns.map(({ pupil, claim }) => (
              <li key={claim.id}>
                <a href={teacherHref(view.group, subject.id, pupil.id)}><strong>{pupil.name}</strong><span className="t-grow">{claim.title}</span></a>
                <span className="muted">{claim.subjects.length === 1 ? 'Only in this subject' : `In ${where(view, claim.subjects)}`}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      <Mistakes view={view} homeworks={homeworks} subject={subject.id} />
    </>
  );
}
