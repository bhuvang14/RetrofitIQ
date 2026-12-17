import { expect, test } from '@playwright/test'

const BLANK = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGNgAAIAAAUAAXpeqz8AAAAASUVORK5CYII=', 'base64')

// an area's first calculation builds its network and tries every upgrade plan
const FIRST_RUN = { timeout: 30_000 }

test('a drain on the city map opens in the dashboard with its own 3D view', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.route('https://tile.openstreetmap.org/**', (route) => route.fulfill({ contentType: 'image/png', body: BLANK }))

  await page.goto('/#city')
  const map = page.getByRole('region', { name: 'City drain map' })
  await expect(map.locator('canvas')).toBeVisible()
  await page.waitForTimeout(3000) // tiles
  await map.scrollIntoViewIfNeeded()
  const box = (await map.boundingBox())!
  const open = page.getByRole('button', { name: 'Open in dashboard' })
  const dropdown = page.getByLabel('Corridor / dataset')

  // click across the map until a drain that serves somewhere is picked
  let opened = false
  for (let y = 0.3; y < 0.8 && !opened; y += 0.02) {
    for (let x = 0.3; x < 0.7 && !opened; x += 0.013) {
      await page.mouse.click(box.x + box.width * x, box.y + box.height * y)
      if (!(await open.isEnabled())) continue
      await open.click()
      await expect(dropdown.or(page.getByRole('alert'))).toBeVisible(FIRST_RUN)
      opened = await dropdown.isVisible()
      if (!opened) await page.getByRole('button', { name: /Only what flows into/ }).click()
    }
  }
  expect(opened).toBe(true)

  await expect(dropdown).toHaveValue(/^area_dr_/, FIRST_RUN)
  await expect(page.getByTestId('scenario')).toContainText('30 mm', FIRST_RUN)
  const view = page.getByRole('region', { name: '3D view of the area' })
  await expect(view.locator('canvas')).toBeVisible(FIRST_RUN)
  await page.waitForTimeout(5000) // let the timeline play through
  await view.screenshot({ path: info.outputPath('3d.png') })
  await page.screenshot({ path: info.outputPath('dashboard.png'), fullPage: true })

  await page.goto('/#report')
  await expect(page.getByRole('region', { name: 'Building risk map' })).toBeVisible(FIRST_RUN)
  await page.getByRole('region', { name: 'Building risk map' }).screenshot({ path: info.outputPath('riskmap.png') })

  // the area is still listed after a reload
  await page.reload()
  await expect(page.getByLabel('Corridor / dataset').locator('option')).toHaveCount(2, FIRST_RUN)
  expect(errors).toEqual([])
})
