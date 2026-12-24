import { useEffect, useState } from 'react';
import type { HardTest, Question } from '../shared/types';
import { Mistakes } from './Mistakes';
import { answerKey, checkSentences, plural, totals, trendSentence, worstSentence } from './model';
import { Bar, Legend, questionName, Shot, Written } from './parts';
import './hard.css';

const COLUMNS = [
  ['total', 'Answers'],
  ['right', 'Right mark'],
  ['flagged', 'Sent to the teacher'],
  ['missed', 'Wrong mark, not noticed'],
  ['returned', 'Too messy, handed back'],
  ['flagged_wrong', 'Sent to the teacher, and the mark was wrong'],
  ['one_run_missed', 'Wrong marks before the check'],
  ['read_exactly', 'Read exactly'],
] as const;

function Levels({ data, questions }: { data: HardTest; questions: Question[] }) {
  const rows = data.levels.map((g) => ({ g, example: data.answers.find((a) => answerKey(a) === g.examples[0]) }));
  const first = rows[0]?.example;
  const question = first && questions.find((q) => q.id === first.question_id);
  const same = first && rows.every(({ example: e }) => e && e.question_id === first.question_id && e.lines.join('\n') === first.lines.join('\n'));
  return (
    <section aria-labelledby="h-levels" className="h-section">
      <h2 id="h-levels">Messier handwriting</h2>
      <p className="muted">
        {same ? `The pictures show the same answer to ${questionName(questions, first.question_id).toLowerCase()} in each handwriting.${question ? ` The question: "${question.text}"` : ''}` : 'Each level has one example answer.'}
      </p>
      <p><strong>{trendSentence(data.levels)} {worstSentence(data.levels)}</strong></p>
      <ul className="h-rows">
        {rows.map(({ g, example }) => (
          <li key={g.code} className="h-level">
            <div className="h-level-head">
              <h3>{g.name}</h3>
              <p className="muted">{g.text}</p>
            </div>
            {example && (
              <div className="h-level-shot">
                {example.crop ? <Shot answer={example} label={`${g.name} handwriting`} /> : <div className="h-shot-text"><Written answer={example} /></div>}
              </div>
            )}
            <div className="h-level-bar"><Bar group={g} /></div>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Kinds({ data }: { data: HardTest }) {
  const kinds = data.kinds.map((g) => ({ g, example: data.answers.find((a) => answerKey(a) === g.examples[0]) }));
  return (
    <section aria-labelledby="h-kinds" className="h-section">
      <h2 id="h-kinds">Other things that make marking hard</h2>
      <p className="muted">Each bar shows shares of its own group. The counts are below it.</p>
      <p><strong>{worstSentence(data.kinds)}</strong></p>
      <ul className="h-rows h-kinds">
        {kinds.map(({ g, example }) => (
          <li key={g.code}>
            <h3>{g.name} <span className="muted h-total">{plural(g.total, 'answer')}</span></h3>
            <p className="muted">{g.text}</p>
            {example?.crop && <Shot answer={example} label={`An example: ${g.name.toLowerCase()}`} />}
            <Bar group={g} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function Numbers({ data }: { data: HardTest }) {
  return (
    <details className="h-numbers">
      <summary>Every number in a table</summary>
      <div className="h-scroll" role="region" aria-label="Table of every number" tabIndex={0}>
        <table>
          <thead><tr><th scope="col">Group</th>{COLUMNS.map(([key, name]) => <th key={key} scope="col">{name}</th>)}</tr></thead>
          <tbody>
            {[...data.levels, ...data.kinds].map((g) => (
              <tr key={g.code}><th scope="row">{g.name}</th>{COLUMNS.map(([key]) => <td key={key}>{g[key]}</td>)}</tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}

function Report({ data, questions }: { data: HardTest; questions: Question[] }) {
  const t = totals(data);
  const times = data.runs === 1 ? 'once' : data.runs === 2 ? 'twice' : `${data.runs} times`;
  return (
    <>
      <div className="h-section">
        <p className="h-intro">The same homework, {t.total} invented answers made hard on purpose, marked {times} by {data.model}.</p>
        {data.source === 'fixture' && <p><strong>Sample data for development.</strong></p>}
        <div className="h-headline">
          <p className="h-hero"><span className="h-figure">{t.missed}</span> {t.missed === 1 ? 'wrong mark' : 'wrong marks'} not noticed, out of {plural(t.marked, 'marked answer')}</p>
          {checkSentences(data).map((s) => <p key={s}>{s}</p>)}
        </div>
        <Legend />
      </div>
      <Levels data={data} questions={questions} />
      <Kinds data={data} />
      <Mistakes data={data} questions={questions} />
      <Numbers data={data} />
      <p className="muted">
        The answers are invented and code draws the handwriting. No real pupil wrote them, so real work can give different results. <a href="./whitepaper.html">Read the limits</a>.
      </p>
    </>
  );
}

/** "How well does it mark?" It loads its own data file when it opens. */
export function HardScreen({ questions }: { questions: Question[] }) {
  const [data, setData] = useState<HardTest | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let open = true;
    fetch('./data/hard-test.json')
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<HardTest>; })
      .then((d) => { if (open) setData(d); })
      .catch((e: unknown) => { if (open) setError(String(e)); });
    return () => { open = false; };
  }, []);
  return (
    <div className="h-root">
      <h1>How well does it mark?</h1>
      {error ? <p role="alert">The test results did not load. Reload the page. ({error})</p>
        : data ? <Report data={data} questions={questions} />
          : <p role="status">Loading the test results…</p>}
    </div>
  );
}
