import '@fontsource/lexend/600.css';
import '@fontsource/atkinson-hyperlegible/400.css';
import '@fontsource/atkinson-hyperlegible/700.css';
import '@fontsource/caveat/500.css';
import '@fontsource/patrick-hand/400.css';
import '@fontsource/kalam/400.css';
import './shared/theme.css';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { StoreProvider } from './shared/store';
import type { Results } from './shared/types';

const root = createRoot(document.getElementById('root')!);
fetch('./data/results.json')
  .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() as Promise<Results>; })
  .then((results) => root.render(<StoreProvider results={results}><App /></StoreProvider>))
  .catch((e: unknown) => root.render(<main className="wrap"><h1>The marks did not load</h1><p>Reload the page. If it fails again, the data file is missing. ({String(e)})</p></main>));
