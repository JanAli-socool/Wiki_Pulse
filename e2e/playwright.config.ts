import { defineConfig } from '@playwright/test';
import { fileURLToPath } from 'node:url';

const e2eDir = fileURLToPath(new URL('.', import.meta.url));
const rootDir = fileURLToPath(new URL('..', import.meta.url));
const backendDir = fileURLToPath(new URL('../backend', import.meta.url));
const frontendDir = fileURLToPath(new URL('../frontend', import.meta.url));

const streamPort = 18010;
const backendPort = 18000;
const frontendPort = 13000;

export default defineConfig({
  testDir: './tests',
  timeout: 45_000,
  expect: {
    timeout: 15_000,
  },
  fullyParallel: false,
  workers: 1,
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${frontendPort}`,
    channel: (process.env.PLAYWRIGHT_CHANNEL ?? 'chrome') as 'chrome' | 'msedge' | 'chromium',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  webServer: [
    {
      command: 'node mock-stream-server.mjs',
      cwd: e2eDir,
      url: `http://127.0.0.1:${streamPort}/health`,
      timeout: 15_000,
      reuseExistingServer: false,
      env: {
        STREAM_PORT: String(streamPort),
      },
    },
    {
      command: `python -m uvicorn main:app --app-dir src --host 127.0.0.1 --port ${backendPort}`,
      cwd: backendDir,
      url: `http://127.0.0.1:${backendPort}/health`,
      timeout: 30_000,
      reuseExistingServer: false,
      env: {
        ...process.env,
        OPENAI_API_KEY: '',
        STREAM_URL: `http://127.0.0.1:${streamPort}/recentchange`,
        STREAM_RECONNECT_BASE_DELAY: '0.1',
        STREAM_RECONNECT_MAX_DELAY: '1',
        LOG_LEVEL: 'WARNING',
        PYTHONUNBUFFERED: '1',
      },
    },
    {
      command: `npm run dev -- --host 127.0.0.1 --port ${frontendPort}`,
      cwd: frontendDir,
      url: `http://127.0.0.1:${frontendPort}`,
      timeout: 30_000,
      reuseExistingServer: false,
      env: {
        ...process.env,
        VITE_API_URL: `http://127.0.0.1:${backendPort}`,
        VITE_WS_URL: `ws://127.0.0.1:${backendPort}/ws`,
      },
    },
  ],
  metadata: {
    rootDir,
  },
});
