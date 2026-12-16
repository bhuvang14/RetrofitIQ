import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react()],
  test: { include: ['src/**/*.test.{ts,tsx}'] }, // e2e/ is run by Playwright
  server: {
    allowedHosts: ['.sg1.manus.computer'],
    fs: { allow: ['..'] }, // the mock response lives in ../contracts
    proxy: { '/api': process.env.BACKEND_URL ?? 'http://127.0.0.1:8000' },
  },
})
