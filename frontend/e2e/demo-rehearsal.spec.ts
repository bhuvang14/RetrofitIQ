import { expect, test, type Page } from '@playwright/test'
import { pathToFileURL } from 'node:url'
import path from 'node:path'

// docs/DEMO.md, step by step, asserting the figures it quotes.
// Offline blocks every request that leaves this machine. The online run calls the public map
// servers, so it only runs when asked for: REHEARSAL_ONLINE=1
const MODES = ['offline', ...(process.env.REHEARSAL_ONLINE ? ['online'] : [])]
const LOCAL = /^(https?:\/\/(localhost|127\.0\.0\.1)[:/]|file:|data:|blob:)/

const go = (page: Page, name: RegExp) => page.getByRole('link', { name }).click()
const hero = (page: Page) => page.getByRole('region', { name: 'Scenario and impact summary' })

async function simulated(page: Page, act: () => Promise<unknown>) {
  const answered = page.waitForResponse('**/api/simulate')
  await act()
  return (await answered).json()
}
const metric = (result: any, key: string) => {
  const found = result.comparison.find((m: { key: string }) => m.key === key)
  return [found.baseline, found.after]
}

async function preset(page: Page, name: string) {
  await go(page, /Scenario simulator/)
  await page.getByLabel('Scenario preset').selectOption(name)
  return simulated(page, () => page.getByRole('button', { name: 'Run simulation' }).click())
}

for (const mode of MODES) {
  test(`demo rehearsal (${mode})`, async ({ page }, info) => {
    test.setTimeout(240_000)
    const errors: string[] = []
    page.on('pageerror', (e) => errors.push(e.message))
    if (mode === 'offline') {
      await page.route((url) => !LOCAL.test(url.href), (route) => route.abort('internetdisconnected'))
    }
    const shot = (name: string) => page.screenshot({ path: info.outputPath(`${mode}-${name}.png`) })
    const started = Date.now()

    await test.step('1. what is real, limitations panel', async () => {
      await page.goto('/')
      await expect(page.getByTestId('scenario')).toContainText('20 mm')
      await expect(page.getByText(/Screening-level prototype/).first()).toBeVisible()
      await page.getByText('Assumptions and limitations').click()
      await expect(page.getByText(/validated against observations/).first()).toBeVisible()
    })

    await test.step('2. dashboard: rainfall changes the summary, guided demo completes', async () => {
      const figures = hero(page).getByText(/→/).first()
      const before = await hero(page).innerText()
      const slider = hero(page).getByRole('slider', { name: 'Rain in one hour' })
      await slider.focus()
      await simulated(page, () => slider.press('End'))
      await expect(page.getByTestId('scenario')).toContainText('60 mm')
      await expect(figures).toBeVisible()
      expect(await hero(page).innerText()).not.toEqual(before)

      await simulated(page, () => page.getByRole('button', { name: /Start guided demo/ }).click())
      const guide = page.getByRole('group', { name: 'Guided demo' })
      await expect(guide).toContainText('Step 1 of 3')
      await expect(guide).toContainText('30 mm')
      await guide.getByRole('button', { name: 'Next' }).click()
      await expect(guide).toContainText('Step 2 of 3')
      // the cascade stages advance by themselves
      await expect(hero(page).getByRole('button', { name: /^t3/ })).toHaveAttribute('aria-pressed', 'true', { timeout: 15_000 })
      await guide.getByRole('button', { name: 'Next' }).click()
      await expect(guide).toContainText('The fix:')
      await guide.getByRole('button', { name: 'Finish' }).click()
      await expect(guide).toBeHidden()

      const ranked = page.getByRole('region', { name: 'Ranked retrofits' })
      const ranks = await ranked.locator('tbody tr td:first-child').allInnerTexts()
      expect(ranks.map((r) => parseInt(r, 10))).toEqual(ranks.map((_, i) => i + 1))
      await shot('2-dashboard')
    })

    await test.step('2b. 3D view plays through its four steps', async () => {
      const view = page.locator('figure.command')
      await view.scrollIntoViewIfNeeded()
      await expect(view.locator('canvas').first()).toBeVisible({ timeout: 30_000 })
      await view.getByRole('button', { name: '▶ Play' }).click()
      await expect(view.locator('.step-caption')).toContainText('Step 2 of 4', { timeout: 20_000 })
      await expect(view.locator('.step-caption')).toContainText('Step 4 of 4', { timeout: 40_000 })
      await expect(view.locator('.map-tag').first()).toBeVisible()
      await view.screenshot({ path: info.outputPath(`${mode}-2b-3d.png`) })
    })

    await test.step('3. storm preset', async () => {
      const storm = await preset(page, 'storm')
      expect(metric(storm, 'service_loss')).toEqual([30, 20])
      expect(storm.request.rainfall.rain_depth_mm).toBe(25)
      expect(storm.request.wind_speed_kmh).toBe(80)
    })

    await test.step('4 and 5. replay t0 to t3, name the bottleneck', async () => {
      await go(page, /Dependencies/)
      const replay = page.getByRole('group', { name: 'Replay' })
      for (const stage of [0, 1, 2, 3]) {
        const button = replay.getByRole('button', { name: new RegExp(`^t${stage}`) })
        await button.click()
        await expect(button).toHaveAttribute('aria-pressed', 'true')
      }
      await expect(page.getByRole('region', { name: 'Cascade events' })).toContainText('fallen tree')
      await expect(page.getByRole('region', { name: 'Ranked choke points' }).getByRole('listitem').first()).toContainText('Substation')
      await shot('4-dependencies')
    })

    await test.step('6. heavy rain: budget, three strategies, portfolios, equity', async () => {
      const heavy = await preset(page, 'heavy_rain')
      expect(metric(heavy, 'service_loss')).toEqual([14, 8])
      expect(metric(heavy, 'lost_facility_count')).toEqual([2, 1])
      expect(heavy.intervention.spent_inr).toBe(23_500_000)
      await go(page, /Adaptation/)
      await expect(page.getByRole('region', { name: 'Strategy comparison' }).locator('tbody tr')).toHaveCount(3)
      await expect(page.getByRole('region', { name: 'Grey and nature-based portfolios' }).locator('tbody tr')).toHaveCount(3)
      const weighted = await simulated(page, () => page.getByRole('checkbox', { name: /Weight by people affected/ }).click())
      expect(weighted.equity.enabled).toBe(true)
      expect(weighted.equity.plan_changed).toBe(false)
      await expect(page.getByText(/weighting leaves the best plan the same/)).toBeVisible()
      await shot('6-adaptation')
      await simulated(page, () => page.getByRole('checkbox', { name: /Weight by people affected/ }).click())
    })

    await test.step('7. upgraded scenario side by side', async () => {
      await go(page, /Dependencies/)
      await expect(page.getByRole('group', { name: /^Before \(no upgrades\)/ })).toBeVisible()
      await expect(page.getByRole('group', { name: /^After \(selected upgrades\)/ })).toBeVisible()
    })

    await test.step('8. copilot degrades cleanly with no key', async () => {
      await go(page, /Copilot/)
      await expect(page.getByText(/Copilot unavailable/)).toBeVisible()
      await expect(page.getByRole('button', { name: 'Ask', exact: true })).toBeDisabled()
    })

    await test.step('9. report: sensitivity and export', async () => {
      await go(page, /Impact report/)
      await page.getByRole('button', { name: 'Run sensitivity check' }).click()
      await expect(page.getByText(/in every variation|under some variations/)).toBeVisible()
      const download = page.waitForEvent('download')
      await page.getByRole('button', { name: 'Download report (HTML)' }).click()
      await (await download).saveAs(info.outputPath(`${mode}-report.html`))
      await shot('9-report')
    })

    await test.step('hot still day', async () => {
      expect(metric(await preset(page, 'hot_still_day'), 'service_loss')).toEqual([30, 0])
    })

    expect(errors).toEqual([])
    console.log(`${mode} rehearsal took ${((Date.now() - started) / 1000).toFixed(1)} s`)
  })
}

test('the recorded demo opens with no backend and no network', async ({ page }) => {
  await page.route((url) => url.protocol !== 'file:', (route) => route.abort('internetdisconnected'))
  await page.goto(pathToFileURL(path.resolve('../docs/demo/index.html')).href)
  const text = await page.locator('body').innerText()
  for (const expected of [/14/, /30/, /recorded/i, /not validated|not been validated/i]) {
    expect(text).toMatch(expected)
  }
})
