import '@fontsource/lexend/600.css';
import '@fontsource/atkinson-hyperlegible/400.css';
import '@fontsource/atkinson-hyperlegible/700.css';
import '@fontsource/caveat/500.css';
import './shared/theme.css';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { useSubject, type Subject } from './shared/route';
import { StoreProvider } from './shared/store';
import type { Results } from './shared/types';

const root = createRoot(document.getElementById('root')!);
const load = (file: string) =>
  fetch(`./data/${file}`).then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<Results>; });

function Homeworks({ homeworks }: { homeworks: Record<Subject, Results> }) {
  const subject = useSubject();
  return <StoreProvider key={subject} subject={subject} results={homeworks[subject]}><App homeworks={homeworks} /></StoreProvider>;
}

Promise.all([load('results.json'), load('science.json')])
  .then(([maths, science]) => root.render(<Homeworks homeworks={{ maths, science }} />))
  .catch((e: unknown) => root.render(<main className="wrap"><h1>The marks did not load</h1><p>Reload the page. If it fails again, the data file is missing. ({String(e)})</p></main>));
