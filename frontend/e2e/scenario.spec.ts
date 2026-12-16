import { expect, test } from '@playwright/test'

// Real browser, real backend, real engine. Nothing is stubbed.
test('configure a scenario, run it, replay it and compare', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByLabel('Corridor / dataset')).toHaveValue('synthetic_corridor_01')
  await page.getByLabel('Rain depth (mm)').fill('60')
  await page.getByLabel('Choose myself').check()
  await page.getByLabel(/Enlarge Drain 2/).check()

  const answered = page.waitForResponse('**/api/simulate')
  await page.getByRole('button', { name: 'Run simulation' }).click()
  const body = await (await answered).json()
  expect(body.intervention.selection_method).toBe('USER_SELECTED')

  await page.getByRole('button', { name: /^t3/ }).click()
  const before = page.getByRole('region', { name: 'Impacts: Before' })
  const after = page.getByRole('region', { name: 'Impacts: After' })
  await expect(before).toContainText('School: lost')
  await expect(after).not.toContainText('School')

  await page.getByRole('button', { name: /^Drain 1/ }).first().click()
  await expect(page.getByRole('region', { name: 'Asset detail' })).toContainText('overflow')

  const loss = page.getByRole('row', { name: /Service loss/ })
  const metric = body.comparison.find((m: { key: string }) => m.key === 'service_loss')
  await expect(loss).toContainText(`${metric.baseline}`)
  await expect(loss).toContainText(`${metric.after}`)
})

test('an engine test network shows the power failure and stopped pump', async ({ page }) => {
  await page.goto('/')
  await page.getByLabel('Corridor / dataset').selectOption('engine_fixture_power_failure')
  await page.getByRole('button', { name: 'Run simulation' }).click()
  await page.getByRole('button', { name: /^t3/ }).click()

  const before = page.getByRole('region', { name: 'Impacts: Before' })
  await expect(before).toContainText('Substation: failed')
  await expect(before).toContainText('pump stopped (no power)')
})
