// Screenshots and a demo video from the running app (scripts/dev.sh run), saved to docs/images.
//   node frontend/tools/capture-screenshots.mjs
import { chromium } from '@playwright/test'
import { mkdir, rename, rm } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../docs/images')
const APP = process.env.APP_URL ?? 'http://localhost:5173'
const SIZE = { width: 1920, height: 1080 }
const LOCAL = /^(https?:\/\/(localhost|127\.0\.0\.1)[:/]|file:|data:|blob:)/
const launch = { channel: process.env.BROWSER_CHANNEL ?? 'msedge', args: ['--use-gl=angle', '--ignore-gpu-blocklist'] }
const wait = (page, ms) => page.waitForTimeout(ms)

await mkdir(OUT, { recursive: true })
const browser = await chromium.launch(launch)

async function open(offline, options = {}) {
  const context = await browser.newContext({ viewport: SIZE, ...options })
  if (offline) await context.route((url) => !LOCAL.test(url.href), (route) => route.abort('internetdisconnected'))
  const page = await context.newPage()
  page.on('pageerror', (e) => console.log('PAGE ERROR', e.message))
  await page.goto(APP)
  await page.getByTestId('scenario').waitFor()
  return { context, page }
}

/** The viewport with this element at the top, below the sticky header. */
async function shot(page, locator, name) {
  if (locator) await locator.evaluate((node) => window.scrollTo(0, node.getBoundingClientRect().top + window.scrollY - 90))
  await wait(page, 800)
  await page.screenshot({ path: path.join(OUT, `${name}.png`) })
  console.log('saved', `${name}.png`)
}
const go = async (page, name) => {
  await page.getByRole('link', { name }).click()
  await wait(page, 1200)
}
const preset = async (page, key) => {
  await go(page, /Scenario simulator/)
  await page.getByLabel('Scenario preset').selectOption(key)
  const answered = page.waitForResponse('**/api/simulate')
  await page.getByRole('button', { name: 'Run simulation' }).click()
  await answered
}
const view3d = async (page, stage) => {
  const view = page.locator('figure.command')
  await view.scrollIntoViewIfNeeded()
  await wait(page, 9000) // tiles
  await view.getByRole('button', { name: new RegExp(`^${stage}\\.`) }).click()
  await wait(page, 6000)
  return view
}

for (const offline of [false, true]) {
  const suffix = offline ? '-offline' : ''
  const { context, page } = await open(offline)
  await preset(page, 'heavy_rain')
  await go(page, /Dashboard/)
  await shot(page, page.getByRole('region', { name: 'Scenario and impact summary' }), `dashboard${suffix}`)
  await shot(page, await view3d(page, 4), `3d-view${suffix}`)

  await go(page, /Dependencies/)
  await shot(page, page.getByRole('region', { name: 'Cascading failure stages' }), `cascade-stages${suffix}`)

  await go(page, /Adaptation/)
  const answered = page.waitForResponse('**/api/simulate')
  await page.getByRole('checkbox', { name: /Weight by people affected/ }).click()
  await answered
  await shot(page, page.getByRole('region', { name: 'Adaptation overview' }), `equity-toggle${suffix}`)
  await shot(page, page.getByRole('region', { name: 'Ranked retrofits' }), `ranked-retrofits${suffix}`)
  await shot(page, page.getByRole('region', { name: 'Grey and nature-based portfolios' }), `portfolios${suffix}`)
  await page.getByRole('checkbox', { name: /Weight by people affected/ }).click()

  await go(page, /City map/)
  await page.getByLabel('Catchment').waitFor()
  await page.getByRole('button', { name: 'Run catchment' }).click()
  await page.getByTestId('provenance-share').waitFor()
  await wait(page, 7000)
  await shot(page, page.locator('.city-controls'), `city-map${suffix}`)

  await go(page, /Dashboard/)
  await page.getByText('Assumptions and limitations').click()
  await shot(page, page.getByText('Assumptions and limitations'), `limitations${suffix}`)

  await go(page, /Impact report/)
  await shot(page, page.getByRole('heading', { name: 'Impact and Reporting Centre' }), `report${suffix}`)
  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Download report (HTML)' }).click()
  const report = path.join(OUT, 'report-export.html')
  await (await download).saveAs(report)
  const exported = await context.newPage()
  await exported.goto(`file://${report.replaceAll('\\', '/')}`)
  await shot(exported, null, `report-export${suffix}`)
  await rm(report)
  await context.close()
}

// the guided demo, as video (WebM: no GIF encoder is assumed)
const { context, page } = await open(false, { viewport: { width: 1280, height: 720 }, recordVideo: { dir: OUT, size: { width: 1280, height: 720 } } })
const guide = page.getByRole('group', { name: 'Guided demo' })
await page.getByRole('button', { name: /Start guided demo/ }).click()
await wait(page, 5000)
await guide.getByRole('button', { name: 'Next' }).click()
await wait(page, 7500)
await guide.getByRole('button', { name: 'Next' }).click()
await wait(page, 5000)
await guide.getByRole('button', { name: 'Finish' }).click()
await page.locator('figure.command').evaluate((n) => n.scrollIntoView({ behavior: 'smooth' }))
await wait(page, 8000)
await page.getByRole('button', { name: '▶ Play' }).click()
await wait(page, 17000)
const video = page.video()
await context.close()
await rm(path.join(OUT, 'demo.webm'), { force: true })
await rename(await video.path(), path.join(OUT, 'demo.webm'))
console.log('saved demo.webm')
await browser.close()
