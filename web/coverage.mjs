// The part of the app that the browser tests run. It fails if one file is below the limit.
// Run "vite build --sourcemap hidden" and the browser tests first. check.sh does this.
import { readdirSync, readFileSync } from 'node:fs';
import { CoverageReport } from 'monocart-coverage-reports';

const LIMIT = 90;
const here = (path) => new URL(path, import.meta.url);
const assets = readdirSync(here('dist/assets/')).filter((f) => f.endsWith('.js'));
const maps = Object.fromEntries(assets.map((f) => [f, JSON.parse(readFileSync(here(`dist/assets/${f}.map`), 'utf8'))]));

const report = new CoverageReport({
  outputDir: here('coverage/report').pathname,
  reports: ['v8', 'json-summary'],
  logging: 'error',
  sourceFilter: (path) => /(^|\/)src\/.*\.tsx?$/.test(path) && !path.includes('node_modules'),
});
report.cleanCache();
for (const f of readdirSync(here('coverage/raw/'))) {
  const entries = JSON.parse(readFileSync(here(`coverage/raw/${f}`), 'utf8'));
  await report.add(entries.flatMap((e) => { const sourceMap = maps[e.url.split('/').pop()]; return sourceMap ? [{ ...e, sourceMap }] : []; }));
}
const { files, summary } = await report.generate();
const row = (name, s) => console.log(name.padEnd(36), ...['lines', 'branches'].map((m) => `${m} ${String(s[m].pct || 100).padStart(5)}%`));
for (const f of files) row(f.sourcePath, f.summary);
row('ALL OF THE APP', summary);
const low = files.filter((f) => ['lines', 'branches'].some((m) => f.summary[m].total && f.summary[m].pct < LIMIT));
if (low.length) { console.error(`Below ${LIMIT}%: ${low.map((f) => f.sourcePath).join(', ')}`); process.exit(1); }
