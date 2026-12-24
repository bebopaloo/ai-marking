import { href } from '../shared/route';
import type { VerifyTest } from '../shared/types';
import { useData } from '../shared/useData';
import { plural } from './model';

/** A count as a sentence with a bar under it. */
function Meter({ title, text, found, of }: { title: string; text: string; found: number; of: number }) {
  return (
    <li>
      <h3>{title}: {found} of {of}</h3>
      <div className="h-meter" aria-hidden="true"><span style={{ width: `${(100 * found) / of}%` }} /></div>
      <p className="muted">{text}</p>
    </li>
  );
}

function Findings({ data }: { data: VerifyTest }) {
  const planted = data.plants.reduce((n, p) => n + p.planted, 0);
  const found = data.plants.reduce((n, p) => n + p.found, 0);
  return (
    <>
      <p>A second AI, the verifier, read each page and tried to prove each mark wrong. To test it, code planted {planted} wrong marks. The first AI had also made {data.real_misses} real mistakes that it did not notice.</p>
      <ul className="h-meters">
        <Meter title="Planted mistakes that it found" found={found} of={planted} text="Code changed these marks, so that they do not fit the page." />
        <Meter title="Real mistakes that it found" found={data.real_found} of={data.real_misses} text="The first AI made these. The verifier uses the same model, and it often reads the page in the same wrong way." />
      </ul>
      <p>
        It disputed {data.right_disputed === 0 ? 'none' : data.right_disputed} of {plural(data.right_marks, 'right mark')}.{' '}
        <strong>{data.in_use ? 'This app uses the verifier.' : 'It does not find enough real mistakes, so this app does not use it.'}</strong>{' '}
        A test with planted mistakes alone would give the wrong answer.
      </p>
      <p><a href={href('catch')}>Try it yourself: catch the AI</a></p>
      <details className="h-numbers">
        <summary>Compare the ways to check the marks</summary>
        <div className="h-scroll" tabIndex={0} role="region" aria-label="Ways to check the marks">
          <table>
            <thead><tr><th scope="col">Way to check</th><th scope="col">Answers marked</th><th scope="col">Wrong marks, not noticed</th><th scope="col">Sent to the teacher</th><th scope="col">Of these, right marks</th></tr></thead>
            <tbody>{data.designs.map((d) => <tr key={d.name}><th scope="row">{d.name}</th><td>{d.marked}</td><td>{d.missed}</td><td>{d.sent}</td><td>{d.sent_right}</td></tr>)}</tbody>
          </table>
        </div>
      </details>
    </>
  );
}

/** What happened when a second AI checked the marks. */
export function Verifier() {
  const { data, error } = useData<VerifyTest>('verify.json');
  return (
    <section aria-labelledby="h-verifier" className="h-section">
      <h2 id="h-verifier">Can a second AI catch the mistakes?</h2>
      {error ? <p role="alert">These results did not load. Reload the page. ({error})</p> : data ? <Findings data={data} /> : <p role="status">Loading…</p>}
    </section>
  );
}
