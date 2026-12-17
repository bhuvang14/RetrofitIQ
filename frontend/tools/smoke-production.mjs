// Smoke test of a production build against an API on another origin (docs/DEPLOY.md).
//   SITE_URL=http://127.0.0.1:4173 node frontend/tools/smoke-production.mjs
import { chromium } from '@playwright/test'

const SITE = process.env.SITE_URL ?? 'http://127.0.0.1:4173'
const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL ?? 'msedge' })
const page = await browser.newPage()
const errors = []
const api = new Set()
page.on('pageerror', (e) => errors.push(e.message))
page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
page.on('response', (r) => r.url().includes('/api/') && api.add(`${r.status()} ${new URL(r.url()).origin}${new URL(r.url()).pathname}`))
await page.goto(SITE)
await page.getByTestId('scenario').waitFor({ timeout: 30_000 })
await page.getByRole('link', { name: /Copilot/ }).click()
await page.getByText(/Copilot unavailable/).waitFor()
await page.getByRole('link', { name: /City map/ }).click()
await page.getByRole('button', { name: 'Run catchment' }).click()
await page.getByTestId('provenance-share').waitFor({ timeout: 30_000 })
await browser.close()
console.log([...api].join('\n'))
console.log(errors.length ? `FAILED\n${errors.join('\n')}` : 'production smoke test passed')
process.exit(errors.length ? 1 : 0)
