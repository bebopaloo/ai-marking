import { percent, type ClassView } from '../shared/model';
import { checkHref, teacherHref } from '../shared/route';
import { placeName, where } from '../shared/Evidence';
import { count, Heading, shade } from './common';
import { Mistakes } from './Mistakes';

/** One class in all the subjects. */
export function ClassScreen({ view }: { view: ClassView }) {
  const all = view.homeworks(), waiting = all.filter((h) => !view.released(h.id));
  const pupils = [...view.pupils].sort((a, b) => (percent(view.total(a.id, all)) ?? 0) - (percent(view.total(b.id, all)) ?? 0));
  const patterns = view.pupils.flatMap((p) => p.claims.map((claim) => ({ pupil: p, claim })));
  return (
    <>
      <Heading
        sub={`${count(view.pupils.length, 'pupil')}, ${count(view.subjects.length, 'subject')}, ${count(all.length, 'marked homework')}.`}
        aside={<p><span className="display t-big">{percent(view.classTotal(all))}%</span> <span className="muted">of all the marks</span></p>}
      >
        Class {view.group} in all subjects
      </Heading>
      {waiting.map((h) => <Waiting key={h.id} view={view} homework={h.id} />)}
      <section className="card" aria-labelledby="marks">
        <h2 id="marks">Marks in each subject</h2>
        <p className="muted">Each number is the percentage of the marks. The pupils are in order, from the lowest total to the highest. Choose a pupil, a subject or a cell.</p>
        <div className="t-scroll" role="region" aria-label="Table of marks" tabIndex={0}>
          <table className="t-marks-table">
            <thead><tr><th scope="col">Pupil</th><th scope="col">All</th>{view.subjects.map((s) => <th key={s.id} scope="col"><a href={teacherHref(view.group, s.id)}>{s.name}</a></th>)}</tr></thead>
            <tbody>{pupils.map((p) => {
              const total = percent(view.total(p.id, all));
              return (
                <tr key={p.id}>
                  <th scope="row"><a href={teacherHref(view.group, 'all', p.id)}>{p.name}</a></th>
                  <td><strong>{total}%</strong></td>
                  {view.subjects.map((s) => {
                    const share = percent(view.total(p.id, s.homeworks)), back = s.homeworks.some((h) => view.sentBack(p.id, h.id));
                    return <td key={s.id}><a className={`t-share-cell ${shade(share)}`} href={teacherHref(view.group, s.id, p.id)} aria-label={`${p.name}, ${s.name}: ${share}%${back ? ', one paper to write again' : ''}`}>{share}{back && <sup>↩</sup>}</a></td>;
                  })}
                </tr>
              );
            })}</tbody>
            <tfoot><tr><th scope="row">Class</th><td><strong>{percent(view.classTotal(all))}%</strong></td>{view.subjects.map((s) => <td key={s.id}><strong>{percent(view.classTotal(s.homeworks))}%</strong></td>)}</tr></tfoot>
          </table>
        </div>
        {pupils.some((p) => all.some((h) => view.sentBack(p.id, h.id))) && <p className="muted">↩ One paper is too untidy to mark, so it is not in the percentage.</p>}
      </section>
      <section className="card" aria-labelledby="patterns">
        <h2 id="patterns">Patterns in the work of one pupil</h2>
        <p className="muted">The AI looks for a habit that repeats in the pupil's work, and that is unusual for this class. The pupil sees a pattern only after you share it.</p>
        <ul className="t-patterns">
          {patterns.map(({ pupil, claim }) => (
            <li key={claim.id}>
              <a href={teacherHref(view.group, 'all', pupil.id)}><strong>{pupil.name}</strong><span className="t-grow">{claim.title}</span></a>
              <span className="muted">{count(claim.seen, 'answer')} in {where(view, claim.subjects)}{view.shared(claim.id) ? '. Shared with the pupil' : '. Not shared yet'}</span>
            </li>
          ))}
        </ul>
      </section>
      <Mistakes view={view} homeworks={all} />
    </>
  );
}

/** A homework that the class cannot see yet. */
export function Waiting({ view, homework }: { view: ClassView; homework: string }) {
  const cells = view.pupils.flatMap((p) => view.cells(p.id, [view.homework(homework)!]));
  const { handBacks } = view.session(homework);
  const papers = view.pupils.filter((p) => p.papers[homework]!.sent_back && !handBacks[p.id]).length;
  const answers = cells.filter((c) => c.open && !c.sentBack).length;
  const open = [papers && `${count(papers, 'untidy paper')}`, answers && `${count(answers, 'answer')}`].filter(Boolean).join(' and ');
  return (
    <section className={open ? 'card alert row between' : 'card tint row between'} aria-label="To check">
      <div>
        <h2>{placeName(view, homework)} waits for your check</h2>
        <p>{open ? `${open} ${papers + answers === 1 ? 'needs' : 'need'} your decision. Then you check a small sample.` : 'Check the small sample, then release the homework.'} The pupils see nothing until you release it.</p>
      </div>
      <a className="btn btn-primary" href={checkHref(homework)}>Check this homework</a>
    </section>
  );
}
