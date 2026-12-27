import { hrefIn, inNewClass, TEN, tenLabel, tenParts, useRoute, type TenHomework, type TenSubject } from '../shared/route';
import type { TenAnswer, TenClaim, TenData, TenPupil } from '../shared/types';
import { useData } from '../shared/useData';
import { count, Heading, useShowCurrent } from '../teacher/common';
import '../teacher/teacher.css';
import './ten.css';

const number = (id: string) => id.slice(1);
const place = (a: { subject: string; question_id: string }) => `${a.subject}/${a.question_id}`;
const answerHref = (pupilId: string, a: { subject: TenHomework; question_id: string }) => hrefIn(`ten/${a.subject}`, 'teacher', 'answer', pupilId, a.question_id, 'ten');
/** "all ten subjects", or the names when there are only a few. */
export const where = (subjects: TenSubject[]) =>
  subjects.length === Object.keys(TEN).length ? 'all ten subjects' : subjects.length > 3 ? `${subjects.length} subjects` : subjects.map((s) => TEN[s]).join(', ').replace(/, ([^,]*)$/, ' and $1');

export function TenScreen() {
  const [, section, asked] = useRoute();
  const newClass = section === 'class-9s' || inNewClass(asked);
  const { data, error } = useData<TenData>(newClass ? 'ten/patterns-4.json' : 'ten/patterns.json');
  if (error) return <Heading sub={`The data file is missing. (${error})`}>The ten subjects did not load</Heading>;
  if (!data) return <Heading>Ten subjects</Heading>;
  return section === 'patterns' ? <Patterns data={data} asked={asked} /> : newClass ? <NewClass data={data} /> : <Overview data={data} />;
}

/** What we planned against what the AI found, then the marks in each homework. */
export function Overview({ data }: { data: TenData }) {
  const all = data.checks.at(-1)!;
  return (
    <div className="t-root">
      <Heading sub={`${data.pupils.length} invented pupils, ten subjects and three homeworks in each subject. We gave ${all.planned} pupils a pattern. The AI did not know which.`}>Ten subjects, one view of each pupil</Heading>
      <div className="ten-facts">
        <p className="card"><strong className="display">{all.found} of {all.planned}</strong> planned patterns found</p>
        <p className="card"><strong className="display">{all.supported} of {all.claims}</strong> claims that the pupil's work supports</p>
        <p className="card"><strong className="display">{all.right.toLocaleString('en-GB')} of {all.answers.toLocaleString('en-GB')}</strong> marks agree with the key</p>
      </div>
      <section className="card" aria-labelledby="ten-checks">
        <h2 id="ten-checks">Three homeworks, from easy to hard</h2>
        <p className="muted">Homework 1 has clear answers and neat writing. Homework 2 has less clear answers and untidy writing. In homework 3, half of the pupils also have messy writing.</p>
        <div className="ten-scroll"><table>
          <thead><tr><th scope="col">Work that the AI read</th><th scope="col">Patterns found</th><th scope="col">Claims that the work supports</th><th scope="col">Marks that agree</th><th scope="col">Sent to the teacher</th><th scope="col">Wrong, not sent</th></tr></thead>
          <tbody>{data.checks.map((c) => (
            <tr key={c.label}><th scope="row">{c.label}</th><td>{c.found} of {c.planned}</td><td>{c.supported} of {c.claims}</td><td>{c.right} of {c.answers}</td><td>{c.flagged}</td><td>{c.missed}</td></tr>
          ))}</tbody>
        </table></div>
        <p>The AI misread the handwriting in all {all.missed} answers that have a wrong mark and did not go to the teacher. In three of them it read the word that it expected, and did not see the pupil's slip.</p>
        <p>We changed the rule for a claim after these results, so that it counts the habit itself. The old rule also found all the planned patterns here. {all.others_with_claim > 0 && `The AI also made ${count(all.others_with_claim, 'claim')} that we did not plan. The mistakes are there: by chance, ${all.others_with_claim === 1 ? 'one more pupil' : `${all.others_with_claim} more pupils`} got several of one kind.`}</p>
      </section>
      <div className="columns">
        <Planned data={data} />
        <section className="card ten-half" aria-labelledby="ten-marks">
          <h2 id="ten-marks">Marks that agree with the key</h2>
          <div className="ten-scroll"><table>
            <thead><tr><th scope="col">Subject</th>{[1, 2, 3].map((n) => <th key={n} scope="col">Homework {n}</th>)}</tr></thead>
            <tbody>{data.subjects.map((s) => (
              <tr key={s.id}><th scope="row">{s.name}</th>{s.homeworks.map((h) => <td key={h.id}><a href={hrefIn(`ten/${h.id}`, 'teacher')} aria-label={`${tenLabel(h.id)}: ${h.right} of ${h.answers}`}>{h.right} of {h.answers}</a></td>)}</tr>
            ))}</tbody>
          </table></div>
        </section>
      </div>
    </div>
  );
}

/** What we planned for each pupil, next to what the AI says. */
function Planned({ data }: { data: TenData }) {
  return (
    <section className="card ten-half" aria-labelledby="ten-planned">
      <h2 id="ten-planned">Planned and found</h2>
      <div className="ten-scroll"><table>
        <thead><tr><th scope="col">Pupil</th><th scope="col">What we planned</th><th scope="col">What the AI says</th></tr></thead>
        <tbody>{data.pupils.map((p) => (
          <tr key={p.id}>
            <th scope="row"><a href={`#/ten/patterns/${p.id}`}>{p.name}</a></th>
            <td>{p.planned ?? <span className="muted">Nothing</span>}{p.listed === false && <span className="muted"> (no name in the list)</span>}</td>
            <td>{p.claims.length ? p.claims.map((c) => <div key={c.title}>{c.title} <span className="muted">({where(c.subjects)})</span></div>) : <span className="muted">No claim</span>}</td>
          </tr>
        ))}</tbody>
      </table></div>
    </section>
  );
}

/** The second class. Some of its patterns have no name in the list that the AI uses for mistakes. */
function NewClass({ data }: { data: TenData }) {
  const all = data.checks[0]!;
  const unnamed = data.pupils.filter((p) => p.listed === false);
  return (
    <div className="t-root">
      <Heading sub={`${data.pupils.length} other pupils, and one new homework in each of the ten subjects. We gave ${all.planned} pupils a new pattern. The AI did not know which.`}>New patterns, in a new class</Heading>
      <div className="ten-facts">
        <p className="card"><strong className="display">{all.found} of {all.planned}</strong> planned patterns found</p>
        <p className="card"><strong className="display">{all.supported} of {all.claims}</strong> claims that the pupil's work supports</p>
        <p className="card"><strong className="display">{all.right} of {all.answers}</strong> marks agree with the key</p>
      </div>
      <section className="card ten-new" aria-labelledby="ten-new">
        <h2 id="ten-new">Can the AI find a pattern that has no name?</h2>
        <p>The AI has a list of names for mistakes. {unnamed.length} of the {all.planned} new patterns are not in that list. The AI found {unnamed.filter((p) => p.found).length} of these {unnamed.length}, and described each one in its own words.</p>
        <p>Our first rule counted names, and it removed one of these correct claims. So we changed the rule after this result. Now Claude looks for the habit itself in the work of the whole class, and code compares each pupil with the others.</p>
        {all.others_with_claim > 0 && <p>The AI found {all.others_with_claim === 1 ? 'one real pattern' : `${all.others_with_claim} real patterns`} that we did not plan.</p>}
        <p>The AI misread the handwriting in all {all.missed} answers that have a wrong mark and did not go to the teacher.</p>
      </section>
      <div className="columns">
        <Planned data={data} />
        <section className="card ten-half" aria-labelledby="ten-marks">
          <h2 id="ten-marks">Marks that agree with the key</h2>
          <div className="ten-scroll"><table>
            <thead><tr><th scope="col">Subject</th><th scope="col">Marks that agree</th><th scope="col">Sent to the teacher</th><th scope="col">Wrong, not sent</th></tr></thead>
            <tbody>{data.subjects.map((s) => s.homeworks.map((h) => (
              <tr key={h.id}><th scope="row">{s.name}</th><td><a href={hrefIn(`ten/${h.id}`, 'teacher')}>{h.right} of {h.answers}</a></td><td>{h.flagged}</td><td>{h.missed}</td></tr>
            )))}</tbody>
          </table></div>
        </section>
      </div>
    </div>
  );
}

function Patterns({ data, asked }: { data: TenData; asked?: string }) {
  const pupil = data.pupils.find((p) => p.id === asked) ?? data.pupils[0]!;
  const list = useShowCurrent(pupil.id);
  return (
    <div className="t-root">
      <Heading sub="What repeats in the marked work of one pupil, in every subject. Only the teachers see this.">Patterns across ten subjects</Heading>
      <div className="columns">
        <nav aria-label="Pupils" className="t-list t-pupils" ref={list}>
          {data.pupils.map((p) => (
            <a key={p.id} href={`#/ten/patterns/${p.id}`} aria-current={p.id === pupil.id ? 'page' : undefined}>
              <span className="t-grow">{p.name}</span><span className={p.claims.length ? 'ten-count' : 'muted'}>{p.claims.length ? count(p.claims.length, 'claim') : 'none'}</span>
            </a>
          ))}
        </nav>
        <section className="t-detail" aria-label="Patterns">
          <h2 className="t-name">{pupil.name}</h2>
          {pupil.claims.length === 0 && <p className="card">There is no claim about this pupil. No kind of mistake stands out from the class.</p>}
          {pupil.claims.map((c, i) => <Claim key={c.title} claim={c} pupil={pupil} mark={i + 1} />)}
          <Grid pupil={pupil} data={data} />
          <details className="card"><summary>What we planned for this invented pupil</summary><p>{pupil.planned ? `${pupil.planned}.` : pupil.claims.length ? 'We planned no pattern. The code gives ordinary mistakes by chance, and this pupil got the same kind in several answers. So the AI found a real pattern that we did not plan.' : 'No pattern. The pupil makes ordinary mistakes of many kinds.'}</p></details>
        </section>
      </div>
    </div>
  );
}

/** The first examples to show: different homeworks and different subjects, where the claim has them. */
export function spread(evidence: TenClaim['evidence'], size: number): TenClaim['evidence'] {
  const picked: TenClaim['evidence'] = [], left = [...evidence];
  const used = (e: TenClaim['evidence'][number]) => {
    const { subject, homework } = tenParts(e.subject)!, parts = picked.map((p) => tenParts(p.subject)!);
    return 10 * parts.filter((p) => p.homework === homework).length + parts.filter((p) => p.subject === subject).length;
  };
  while (left.length && picked.length < size) {
    const next = left.reduce((best, e) => (used(e) < used(best) ? e : best));
    picked.push(next);
    left.splice(left.indexOf(next), 1);
  }
  return picked;
}

function Claim({ claim, pupil, mark }: { claim: TenClaim; pupil: TenPupil; mark: number }) {
  const crops = new Map(pupil.answers.map((a) => [place(a), a]));
  const first = spread(claim.evidence, 4), rest = claim.evidence.filter((e) => !first.includes(e));
  const shown = (list: TenClaim['evidence']) => (
    <div className="ten-evidence">
      {list.map((e) => {
        const a = crops.get(place(e))!;
        return (
          <figure key={place(e)}>
            <figcaption><a href={answerHref(pupil.id, e)}>{tenLabel(e.subject)}, Q{number(e.question_id)}: {a.marks} of {a.of}</a> {e.note}</figcaption>
            {a.crop && <img src={`./data/${a.crop}`} loading="lazy" alt={`${pupil.name}'s answer to ${tenLabel(e.subject)}, question ${number(e.question_id)}`} />}
          </figure>
        );
      })}
    </div>
  );
  return (
    <article className="card ten-claim" aria-label={claim.title}>
      <div className="row"><span className={`ten-mark ten-mark-${mark}`} aria-hidden="true">{mark}</span><h3 className="ten-title">{claim.title}</h3></div>
      <p>{claim.text}</p>
      <p><strong>{count(claim.evidence.length, 'answer')} in {where(claim.subjects)}.</strong> <span className="muted">The AI then looked for this habit in all the work of the class. It counted {count(claim.seen, 'answer')} of this pupil. Usual in this class: about {claim.expected.toFixed(1)}.</span></p>
      {shown(first)}
      {rest.length > 0 && <details><summary>Show {count(rest.length, 'more answer')}</summary>{shown(rest)}</details>}
      <div className="ten-try"><h4>Try next</h4><p>{claim.try_next}</p></div>
    </article>
  );
}

/** Every answer of the pupil. A coloured cell is evidence for a claim, and its number says which one. */
function Grid({ pupil, data }: { pupil: TenPupil; data: TenData }) {
  const columns = data.subjects[0]!.homeworks.map((_, i) => i + 1);
  const claimOf = (a: TenAnswer) => pupil.claims.findIndex((c) => c.evidence.some((e) => place(e) === place(a))) + 1;
  return (
    <section className="card" aria-labelledby="ten-all">
      <h3 id="ten-all">All the answers</h3>
      <p className="muted">Each cell shows the marks. A coloured cell shows the pattern with that number.</p>
      <div className="ten-scroll"><table className="ten-grid">
        <thead>
          <tr><th scope="col" rowSpan={2}>Subject</th>{columns.map((n) => <th key={n} scope="colgroup" colSpan={6} className="ten-first">{columns.length > 1 ? `Homework ${n}` : 'Question'}</th>)}</tr>
          <tr>{columns.map((h) => [1, 2, 3, 4, 5, 6].map((n) => <th key={`${h}-${n}`} scope="col" className={n === 1 ? 'ten-first' : undefined}>Q{n}</th>))}</tr>
        </thead>
        <tbody>{data.subjects.map((s) => (
          <tr key={s.id}>
            <th scope="row">{s.name}</th>
            {s.homeworks.map((h) => pupil.answers.filter((a) => a.subject === h.id).map((a, i) => {
              const claim = claimOf(a), name = a.theme ? data.names[a.theme] : null;
              return (
                <td key={place(a)} className={i === 0 ? 'ten-first' : undefined}>
                  <a href={answerHref(pupil.id, a)} title={name ?? undefined} className={claim ? `ten-mark-${claim}` : a.marks === a.of ? 'ten-full' : 'ten-lost'}
                    aria-label={`${tenLabel(h.id)}, question ${number(a.question_id)}: ${a.marks} of ${a.of}${name ? `, ${name}` : ''}${claim ? `, evidence for pattern ${claim}` : ''}`}>
                    {a.marks}/{a.of}{claim > 0 && <sup>{claim}</sup>}
                  </a>
                </td>
              );
            }))}
          </tr>
        ))}</tbody>
      </table></div>
    </section>
  );
}
