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

const url = 'http://localhost:5311';

// The tests run against the built app, so run "vite build" first. check.sh does this.
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  workers: 6,
  timeout: 45_000,
  reporter: 'list',
  use: { baseURL: url, browserName: 'chromium', launchOptions: { executablePath: installedChromium() } },
  webServer: { command: 'pnpm exec vite preview --port 5311 --strictPort', url, reuseExistingServer: false },
});
