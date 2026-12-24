import { existsSync, readdirSync } from 'node:fs';
import { homedir, platform } from 'node:os';
import { join } from 'node:path';
import { defineConfig } from '@playwright/test';

/** The newest headless Chromium that is already on this computer. The tests download nothing. */
function installedChromium(): string {
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH
    ?? join(homedir(), platform() === 'darwin' ? 'Library/Caches/ms-playwright' : '.cache/ms-playwright');
  const prefix = 'chromium_headless_shell-';
  const builds = (existsSync(cache) ? readdirSync(cache) : [])
    .filter((name) => name.startsWith(prefix))
    .sort((a, b) => Number(b.slice(prefix.length)) - Number(a.slice(prefix.length)));
  for (const build of builds) {
    for (const folder of readdirSync(join(cache, build), { withFileTypes: true })) {
      if (!folder.isDirectory()) continue;
      const found = ['chrome-headless-shell', 'headless_shell'].map((bin) => join(cache, build, folder.name, bin)).find((p) => existsSync(p));
      if (found) return found;
    }
  }
  throw new Error(`No headless Chromium in ${cache}`);
}

// Each run takes its own port, so that two runs in different worktrees do not clash. The workers inherit it.
const port = (process.env.E2E_PORT ??= String(20_000 + Math.floor(Math.random() * 20_000)));
const url = `http://localhost:${port}`;

// The tests run against the built app, so run "vite build" first. check.sh does this.
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  workers: 6,
  timeout: 45_000,
  reporter: 'list',
  use: { baseURL: url, browserName: 'chromium', launchOptions: { executablePath: installedChromium() } },
  webServer: { command: `pnpm exec vite preview --port ${port} --strictPort`, url, reuseExistingServer: false },
});
