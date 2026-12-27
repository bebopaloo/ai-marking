import '@fontsource/lexend/600.css';
import '@fontsource/atkinson-hyperlegible/400.css';
import '@fontsource/atkinson-hyperlegible/700.css';
import './shared/theme.css';
import { createRoot } from 'react-dom/client';
import { App } from './App';
import { AppProvider, readFile } from './shared/store';
import type { ClassData } from './shared/types';

const root = createRoot(document.getElementById('root')!);
Promise.all([readFile<ClassData>('class-9T'), readFile<ClassData>('class-9S')])
  .then(([first, second]) => root.render(<AppProvider classes={{ '9T': first, '9S': second }}><App /></AppProvider>))
  .catch((e: unknown) => root.render(<main className="wrap"><h1>The marks did not load</h1><p>Reload the page. If it fails again, the data file is missing. ({String(e)})</p></main>));
