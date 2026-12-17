import { defineConfig } from '@playwright/test'

// Ports differ from the dev ports so a running app is left alone.
const python = process.env.PYTHON ??
  (process.platform === 'win32' ? '../backend/.venv/Scripts/python' : '../backend/.venv/bin/python')

export default defineConfig({
  testDir: 'e2e',
  workers: 1, // one backend serves them all, and a slow simulation would stall the others
  timeout: 90_000,
  use: { baseURL: 'http://localhost:5299', channel: process.env.BROWSER_CHANNEL ?? 'msedge' },
  webServer: [
    {
      command: `"${python}" -m uvicorn app.main:app --app-dir ../backend --port 8055`,
      url: 'http://127.0.0.1:8055/health',
      // blank key: the tests must never call the paid model service
      env: { PYTHONDONTWRITEBYTECODE: '1', ANTHROPIC_API_KEY: '' },
    },
    {
      command: 'node node_modules/vite/bin/vite.js --port 5299 --strictPort --bypass-lock',
      url: 'http://localhost:5299',
      env: { BACKEND_URL: 'http://127.0.0.1:8055', VITE_USE_MOCK: 'false' },
    },
  ],
})
