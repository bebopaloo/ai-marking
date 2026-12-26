import '@fontsource/lexend/600.css';
import '@fontsource/atkinson-hyperlegible/400.css';
import '@fontsource/atkinson-hyperlegible/700.css';
import '@fontsource/caveat/500.css';
import './shared/theme.css';
import { createRoot } from 'react-dom/client';
import { App, type TwoHomeworks } from './App';
import { useSubject, type Subject } from './shared/route';
import { StoreProvider } from './shared/store';
import type { Results } from './shared/types';
import { useData } from './shared/useData';

const root = createRoot(document.getElementById('root')!);
const load = (file: string) =>
  fetch(`./data/${file}`).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<Results>; });

function Homeworks({ homeworks }: { homeworks: TwoHomeworks }) {
  const subject = useSubject();
  if (subject.startsWith('ten/')) return <TenHomework key={subject} subject={subject} homeworks={homeworks} />;
  return <StoreProvider key={subject} subject={subject} results={homeworks[subject === 'science' ? 'science' : 'maths']}><App homeworks={homeworks} /></StoreProvider>;
}

/** One of the ten subjects. Its marks load when it opens. */
function TenHomework({ subject, homeworks }: { subject: Subject; homeworks: TwoHomeworks }) {
  const { data, error } = useData<Results>(`${subject}.json`);
  if (error) return <main className="wrap"><h1>The marks did not load</h1><p>Reload the page. ({error})</p></main>;
  return data && <StoreProvider subject={subject} results={data}><App homeworks={homeworks} /></StoreProvider>;
}

Promise.all([load('results.json'), load('science.json')])
  .then(([maths, science]) => root.render(<Homeworks homeworks={{ maths, science }} />))
  .catch((e: unknown) => root.render(<main className="wrap"><h1>The marks did not load</h1><p>Reload the page. If it fails again, the data file is missing. ({String(e)})</p></main>));
