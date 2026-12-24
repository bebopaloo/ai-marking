import { useState } from 'react';
import type { HardAnswer, HardTest, Question } from '../shared/types';
import { answerKey, differing, plural, wrongAnswers } from './model';
import { questionName, Shot, Written } from './parts';

const FIRST = 4;
const MORE = 8;

function Mistake({ answer: a, group, questions }: { answer: HardAnswer; group: string; questions: Question[] }) {
  const differs = a.read_exactly ? [] : differing(a.lines, a.read_lines);
  const title = `${questionName(questions, a.question_id)}, pupil ${a.pupil_id}`;
  const missed = a.outcome === 'missed';
  const question = questions.find((q) => q.id === a.question_id);
  return (
    <li className="h-item">
      <h3>{title}</h3>
      <p><strong className={`h-tag ${missed ? 'h-tag-missed' : 'h-tag-flagged'}`}>{missed ? 'Wrong mark, not noticed' : 'Wrong mark, sent to the teacher'}</strong> <span className="muted">{group}</span></p>
      {question && <p>{question.text}</p>}
      <div className="h-evidence">
        {a.crop && <Shot answer={a} label={`Page image for ${title}`} />}
        <div>
          <h4>The pupil wrote</h4>
          <Written answer={a} />
        </div>
        <div>
          <h4>The AI read</h4>
          {a.read_lines.length === 0 ? <p className="muted">Nothing.</p> : (
            <ol className="h-lines">
              {a.read_lines.map((line, i) => (
                <li key={i}>{differs[i] ? <><mark>{line}</mark> <span className="h-differs">differs from the page</span></> : line}</li>
              ))}
            </ol>
          )}
          {!a.read_exactly && !differs.some(Boolean) && <p className="h-differs">The AI did not read every line.</p>}
        </div>
      </div>
      <dl className="h-facts">
        <div><dt>Fair mark</dt><dd>{a.fair_marks.join(' or ')}</dd></div>
        <div><dt>AI's mark</dt><dd>{a.suggested_marks} (runs gave {a.run_marks.join(' and ')})</dd></div>
        <div><dt>Flag</dt><dd>{a.flag ? a.flag.detail : 'No flag'}</dd></div>
        {a.note && <div><dt>What is hard</dt><dd>{a.note}</dd></div>}
      </dl>
    </li>
  );
}

export function Mistakes({ data, questions }: { data: HardTest; questions: Question[] }) {
  const [filter, setFilter] = useState('all');
  const [limit, setLimit] = useState(FIRST);
  const groups = [...data.levels, ...data.kinds];
  const wrong = wrongAnswers(data);
  const shown = filter === 'all' ? wrong : wrong.filter((a) => a.group === filter);
  const missed = shown.filter((a) => a.outcome === 'missed').length;
  const name = (code: string) => groups.find((g) => g.code === code)?.name ?? code;
  const buttons = [{ code: 'all', name: 'All wrong marks', n: wrong.length },
    ...groups.map((g) => ({ code: g.code, name: g.name, n: wrong.filter((a) => a.group === g.code).length })).filter((g) => g.n > 0)];
  return (
    <section aria-labelledby="h-mistakes" className="h-section">
      <h2 id="h-mistakes">Look at the mistakes</h2>
      {wrong.length === 0 ? <p>There are no wrong marks to show.</p> : (
        <>
          <div className="h-filters" role="group" aria-label="Filter the wrong marks">
            {buttons.map((b) => (
              <button key={b.code} type="button" className="btn" aria-pressed={filter === b.code} onClick={() => { setFilter(b.code); setLimit(FIRST); }}>
                {b.name} ({b.n})
              </button>
            ))}
          </div>
          <p role="status">
            {missed === 0 ? 'No wrong mark here went unnoticed. ' : `${plural(missed, 'wrong mark')} not noticed, shown first. `}
            Showing {Math.min(limit, shown.length)} of {shown.length}.
          </p>
          <ul className="h-items">
            {shown.slice(0, limit).map((a) => <Mistake key={answerKey(a)} answer={a} group={name(a.group)} questions={questions} />)}
          </ul>
          {shown.length > limit && <button type="button" className="btn h-more" onClick={() => setLimit(limit + MORE)}>Show more</button>}
        </>
      )}
    </section>
  );
}
