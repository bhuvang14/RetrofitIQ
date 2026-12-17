import { expect, test, type Page } from '@playwright/test'

// Every screen: no console errors, every control named, main action reachable with the keyboard.
// AXE_PATH=<axe-core/axe.min.js> also prints axe's WCAG A and AA findings, contrast included.
const SCREENS = [
  { hash: 'home', ready: /Watch the storm/, action: /Watch the storm/ },
  { hash: 'dashboard', ready: /Start guided demo/, action: /Start guided demo/ },
  { hash: 'simulator', ready: 'Run simulation', action: 'Run simulation' },
  { hash: 'dependencies', ready: /^t0/, action: /^t0/ },
  { hash: 'copilot', ready: 'Ask', action: null }, // Ask is disabled with no key
  { hash: 'adaptation', ready: null, action: null },
  { hash: 'report', ready: 'Download report (HTML)', action: 'Download report (HTML)' },
  { hash: 'city', ready: 'Run catchment', action: 'Run catchment' },
]

/** Visible controls that a screen reader would announce without a name. */
const unnamed = (page: Page) => page.evaluate(() =>
  [...document.querySelectorAll<HTMLElement>('button, a[href], input, select, textarea, summary, [role=button], [tabindex="0"]')]
    .filter((el) => el.checkVisibility())
    .filter((el) => {
      const labelled = el.getAttribute('aria-labelledby')?.split(' ').map((id) => document.getElementById(id)?.textContent).join('')
      const labels = [...((el as HTMLInputElement).labels ?? [])].map((label) => label.textContent).join('')
      const own = el.matches('input, select, textarea') ? '' : el.textContent
      return !`${el.getAttribute('aria-label') ?? ''}${labelled ?? ''}${labels}${own}${el.getAttribute('title') ?? ''}`.trim()
    })
    .map((el) => el.outerHTML.slice(0, 120)))

async function tabTo(page: Page, name: string | RegExp) {
  const target = page.getByRole('button', { name, exact: typeof name === 'string' }).first()
  await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur())
  for (let presses = 0; presses < 200; presses++) {
    await page.keyboard.press('Tab')
    if (await target.evaluate((el) => el === document.activeElement)) return true
  }
  return false
}

test('every screen is usable and quiet', async ({ page }) => {
  test.setTimeout(240_000)
  const errors: string[] = []
  const problems: string[] = []
  let screen = ''
  page.on('pageerror', (e) => errors.push(`${screen}: ${e.message}`))
  page.on('console', (m) => m.type() === 'error' && errors.push(`${screen}: ${m.text()}`))
  // the public map servers are not under test and would make the run depend on the network
  await page.route((url) => !/^(https?:\/\/(localhost|127\.0\.0\.1)[:/]|data:|blob:)/.test(url.href), (route) => route.abort())

  await page.goto('/')
  await expect(page.getByTestId('scenario')).toContainText('mm')
  for (const { hash, ready, action } of SCREENS) {
    screen = hash
    await page.evaluate((to) => { window.location.hash = to }, hash)
    const shown = ready ? page.getByRole('button', { name: ready, exact: typeof ready === 'string' }) : page.getByRole('region', { name: 'Strategy comparison' })
    await expect(shown.first()).toBeVisible({ timeout: 30_000 })
    if (hash === 'city') {
      await page.getByRole('button', { name: 'Run catchment' }).click()
      await expect(page.getByTestId('provenance-share')).toBeVisible({ timeout: 30_000 })
    }
    await page.waitForTimeout(1500)
    problems.push(...(await unnamed(page)).map((html) => `${hash}: no name: ${html}`))
    if (action && !(await tabTo(page, action))) problems.push(`${hash}: keyboard cannot reach ${action}`)
    if (process.env.AXE_PATH) {
      await page.addScriptTag({ path: process.env.AXE_PATH })
      const found = await page.evaluate(async () => (await (window as any).axe.run(document,
        { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } })).violations.map((v: any) =>
        `${v.id} [${v.impact}] x${v.nodes.length}: ${v.nodes.slice(0, 3).map((n: any) => `${n.target.join(' ')} ${n.any[0]?.data?.contrastRatio ?? ''}`).join(' | ')}`))
      console.log(`--- axe ${hash}: ${found.length ? '\n' + found.join('\n') : 'no findings'}`)
    }
  }
  // the blocked map servers above are expected to be reported by the browser
  expect(errors.filter((e) => !/Failed to load resource|ERR_FAILED|openfreemap|openstreetmap|AJAXError|Failed to fetch/i.test(e))).toEqual([])
  expect(problems).toEqual([])
})
