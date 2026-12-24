import { useEffect, useRef, useState } from 'react';
import { plural } from '../hard/model';
import { questionName, Shot } from '../hard/parts';
import '../hard/hard.css';
import { href } from '../shared/route';
import type { CatchItem, Question, VerifyTest } from '../shared/types';
import { useData } from '../shared/useData';
import { explain, type Guess, SAID, truth, verifierCorrect } from './model';
import './catch.css';

function Marked({ item, question }: { item: CatchItem; question: Question }) {
  return (
    <div className="h-evidence">
      <Shot answer={{ ...item, crossed_out: [] }} label="The pupil's page" />
      <div>
        <h3>The AI read</h3>
        <ol className="h-lines">{item.read_lines.map((line, i) => <li key={i}>{line}</li>)}</ol>
        <h3>The AI gave {item.marks} of {plural(question.marks, 'mark')}</h3>
        <ul className="c-scheme">
          {question.scheme.map((s) => {
            const given = item.awarded.includes(s.code);
            return <li key={s.code}><span aria-hidden="true" className="c-tick">{given ? '✓' : '✗'}</span> <span className="h-sr">{given ? 'Given: ' : 'Not given: '}</span>{s.text}</li>;
          })}
        </ul>
      </div>
    </div>
  );
}

function Truth({ item, guess }: { item: CatchItem; guess: Guess }) {
  const wrong = truth(item) === 'wrong';
  return (
    <>
      <p><strong>{guess === truth(item) ? 'Yes.' : 'No.'} The mark is {truth(item)}.</strong>{wrong && ` The fair mark is ${item.fair_marks.join(' or ')}.`} {explain(item)}</p>
      {wrong && <p>{item.planted ? 'Code planted this mistake.' : 'The AI really made this mistake.'}</p>}
      <p><strong>The second AI:</strong> {SAID[item.verdict]} {verifierCorrect(item) ? 'That was correct.' : 'It did not see the mistake.'}</p>
    </>
  );
}

function End({ items, guesses, questions, again }: { items: CatchItem[]; guesses: Guess[]; questions: Question[]; again: () => void }) {
  const mine = items.filter((item, i) => guesses[i] === truth(item)).length;
  const count = (list: CatchItem[]) => `${list.filter(verifierCorrect).length} of ${list.length}`;
  const wrong = items.filter((i) => truth(i) === 'wrong');
  return (
    <>
      <div className="h-headline">
        <p className="h-hero">You were correct on {mine} of {items.length}. The second AI was correct on {items.filter(verifierCorrect).length}.</p>
        <p>It found {count(wrong.filter((i) => i.planted))} planted mistakes here, and {count(wrong.filter((i) => !i.planted))} real ones.</p>
      </div>
      <p>We chose the two real mistakes because a person can read these pages. In the full test, the second AI found almost all the planted mistakes, but few real ones. So a person must still check a sample of the marks.</p>
      <div className="h-scroll" tabIndex={0} role="region" aria-label="Your answers">
        <table className="c-table">
          <thead><tr><th scope="col">Answer</th><th scope="col">The mark</th><th scope="col">You</th><th scope="col">Second AI</th></tr></thead>
          <tbody>
            {items.map((item, i) => (
              <tr key={item.crop}>
                <th scope="row">{questionName(questions, item.question_id)}</th>
                <td>{truth(item) === 'right' ? 'Right' : item.planted ? 'Wrong, planted' : 'Wrong, a real mistake'}</td>
                <td>{guesses[i] === truth(item) ? 'Correct' : 'Not correct'}</td>
                <td>{verifierCorrect(item) ? 'Correct' : 'Not correct'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="row"><a className="btn" href={href('test')}>See the full test</a><button className="btn" onClick={again}>Start again</button></div>
    </>
  );
}

function Exercise({ items, questions }: { items: CatchItem[]; questions: Question[] }) {
  const [guesses, setGuesses] = useState<Guess[]>([]);
  const [at, setAt] = useState(0);
  const heading = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);
  // Each new answer starts at its heading, for the keyboard and for a small screen.
  useEffect(() => { if (moved.current) heading.current?.focus(); }, [at]);
  const go = (n: number) => { moved.current = true; setAt(n); };
  const item = items[at];
  const question = item && questions.find((q) => q.id === item.question_id);
  const guess = guesses[at];
  if (!item || !question) {
    return (
      <section className="h-section">
        <h2 ref={heading} tabIndex={-1}>Your result</h2>
        <End items={items} guesses={guesses} questions={questions} again={() => { setGuesses([]); go(0); }} />
      </section>
    );
  }
  return (
    <section className="h-section" aria-labelledby="c-title">
      <h2 id="c-title" ref={heading} tabIndex={-1}>Answer {at + 1} of {items.length}</h2>
      <div className="h-item">
        <p><strong>{questionName(questions, item.question_id)}.</strong> {question.text}</p>
        <Marked item={item} question={question} />
        <div role="status" className="c-truth">{guess && <Truth item={item} guess={guess} />}</div>
        {guess
          ? <div><button className="btn btn-primary" autoFocus onClick={() => go(at + 1)}>{at + 1 < items.length ? 'Next answer' : 'See your result'}</button></div>
          : (
            <div role="group" aria-label="Is the mark right?" className="row">
              {(['right', 'wrong'] as const).map((g) => <button key={g} className="btn" onClick={() => setGuesses([...guesses, g])}>The mark is {g}</button>)}
            </div>
          )}
      </div>
    </section>
  );
}

/** "Catch the AI": the reader checks some marks, then sees the truth and what the second AI said. */
export function CatchScreen({ questions }: { questions: Question[] }) {
  const { data, error } = useData<VerifyTest>('verify.json');
  return (
    <div className="h-root">
      <div className="h-section">
        <h1>Catch the AI</h1>
        <p className="h-intro">An AI marked these answers. Some marks are right and some are wrong. Compare each mark with the pupil's page. A second AI checked the same marks.</p>
      </div>
      {error ? <p role="alert">The exercise did not load. Reload the page. ({error})</p>
        : data ? <Exercise items={data.items} questions={questions} /> : <p role="status">Loading the exercise…</p>}
      <p className="muted">The answers are invented and code draws the handwriting.</p>
    </div>
  );
}
