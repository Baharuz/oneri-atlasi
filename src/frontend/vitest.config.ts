import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, '../..');
const nm = path.resolve(__dirname, 'node_modules');

export default defineConfig({
  resolve: {
    alias: {
      react: path.resolve(nm, 'react'),
      'react-dom': path.resolve(nm, 'react-dom'),
      vitest: path.resolve(nm, 'vitest'),
      '@testing-library/react': path.resolve(nm, '@testing-library/react'),
      '@testing-library/user-event': path.resolve(nm, '@testing-library/user-event'),
    },
  },
  server: {
    fs: {
      allow: [repoRoot],
    },
  },
  test: {
    environment: 'jsdom',
    include: ['../../tests/frontend/**/*.test.{ts,tsx}'],
  },
});
