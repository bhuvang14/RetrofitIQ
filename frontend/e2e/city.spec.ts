import { expect, test } from '@playwright/test'

// one transparent pixel, so the screenshot shows only what the app draws
const BLANK_TILE = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGBgAAAABQABpfZFQAAAAABJRU5ErkJggg==', 'base64')

test('city map draws drains from tiles and runs one catchment', async ({ page }, info) => {
  const errors: string[] = []
  const tileRanges: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
  page.on('request', (r) => r.url().endsWith('city.pmtiles') && tileRanges.push(r.headers().range ?? 'whole file'))
  await page.route('https://tile.openstreetmap.org/**', (route) => route.fulfill({ contentType: 'image/png', body: BLANK_TILE }))

  await page.goto('/#city')
  await expect(page.getByLabel('Catchment')).toHaveValue('c001')
  await expect(page.getByRole('region', { name: 'City drain map' }).locator('canvas')).toBeVisible()
  const answered = page.waitForResponse('**/api/v1/city/simulate')
  await page.getByRole('button', { name: 'Run catchment' }).click()
  const result = await (await answered).json()
  expect(result.summary.overflowing_drains).toBeGreaterThan(0)
  await expect(page.getByTestId('provenance-share')).toContainText('%')
  await page.waitForTimeout(2500) // let the map fetch and draw its tiles
  await page.screenshot({ path: info.outputPath('city.png'), fullPage: true })

  // only parts of the tile file are read, never the whole map at once
  expect(tileRanges.length).toBeGreaterThan(1)
  expect(tileRanges).not.toContain('whole file')
  expect(errors).toEqual([])
})
