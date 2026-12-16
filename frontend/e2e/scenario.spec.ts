import { expect, test, type Page } from '@playwright/test'

// Real browser, real backend, real engine. Only the map tiles are stubbed.
const BLANK_TILE = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64')
const go = (page: Page, name: RegExp) => page.getByRole('link', { name }).click()

async function runAndRead(page: Page, button: string) {
  const answered = page.waitForResponse('**/api/simulate')
  await page.getByRole('button', { name: button }).click()
  return (await answered).json()
}

test('dashboard → storm → replay → choke point → budget → strategies → report', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
  const shot = (name: string) => page.screenshot({ path: info.outputPath(`${name}.png`), fullPage: true })

  // map tiles are stubbed, so the test never calls the OpenStreetMap servers
  await page.route('https://tile.openstreetmap.org/**', (route) => route.fulfill({ contentType: 'image/png', body: BLANK_TILE }))
  await page.goto('/')
  await expect(page.getByTestId('scenario')).toBeVisible()
  await expect(page.getByRole('region', { name: 'Street map of the corridor' })).toContainText('OpenStreetMap')
  await page.getByRole('button', { name: /Plan view/ }).click()
  await expect(page.getByRole('img', { name: 'Corridor map' })).toBeVisible()
  await shot('1-dashboard')

  await go(page, /Scenario simulator/)
  await page.getByLabel('Scenario preset').selectOption('storm')
  const storm = await runAndRead(page, 'Run simulation')
  expect(storm.active_hazards).toEqual(['rainfall', 'wind'])
  await shot('2-simulator')

  await go(page, /Dependencies/)
  await page.getByRole('button', { name: /^t3/ }).click()
  await expect(page.getByRole('region', { name: 'Cascade events' })).toContainText('fallen tree')
  const top = storm.choke_points[0]
  await expect(page.getByRole('region', { name: 'Ranked choke points' })).toContainText(top.label)
  await shot('3-dependencies')

  await go(page, /Copilot/)
  await expect(page.getByText(/Copilot unavailable/)).toBeVisible()
  await shot('4-copilot')

  await go(page, /Adaptation/)
  await page.getByLabel(/Budget/).fill('6000000')
  const compared = await runAndRead(page, 'Compare strategies')
  const table = page.getByRole('region', { name: 'Strategy comparison' })
  await expect(table.locator('tbody tr')).toHaveCount(3)
  expect(compared.intervention.spent_inr).toBeLessThanOrEqual(6000000)
  await shot('5-adaptation')

  await go(page, /Impact report/)
  const loss = compared.comparison.find((m: { key: string }) => m.key === 'service_loss')
  await expect(page.getByRole('row', { name: /^Service loss/ })).toContainText(`${loss.baseline}`)
  await page.getByRole('button', { name: 'Run sensitivity check' }).click()
  await expect(page.getByText(/in every variation|under some variations/)).toBeVisible()
  const download = page.waitForEvent('download')
  await page.getByRole('button', { name: 'Download report (HTML)' }).click()
  await (await download).saveAs(info.outputPath('report.html'))
  await shot('6-report')

  expect(errors).toEqual([])
})

test('a hot still day loses power and an upgrade budget restores it', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByTestId('scenario')).toBeVisible()
  await go(page, /Scenario simulator/)
  await page.getByLabel('Scenario preset').selectOption('hot_still_day')
  const hot = await runAndRead(page, 'Run simulation')

  expect(hot.active_hazards).toEqual(['heat', 'wind', 'air_quality'])
  const after = hot.comparison.find((m: { key: string }) => m.key === 'service_loss')
  expect(after.after).toBeLessThan(after.baseline)

  await go(page, /Dashboard/)
  await expect(page.getByText(/Air quality: Poor/)).toBeVisible()
})
