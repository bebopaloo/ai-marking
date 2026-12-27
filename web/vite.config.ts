import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

// base './' lets the built folder work at any address, with no server.
export default defineConfig({
  base: './',
  plugins: [react()],
  test: { include: ['src/**/*.test.ts'] },
});
