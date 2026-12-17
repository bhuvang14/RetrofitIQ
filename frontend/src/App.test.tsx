// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import example from '../../contracts/simulate-mock-response.json'
import App from './App'
import { LIMITS, VALIDATION_STATUS } from './components/Limitations'
import AssetMap from './components/AssetMap'
import Safe3D from './components/Safe3D'
import Portfolios from './components/Portfolios'
import { reportHtml } from './modules/Report'
import type { Area, SimulateResponse } from './types'

const fetchMock = vi.fn()
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

const AREA: Area = {
  area_id: 'koramangala_80ft_synthetic', label: 'Demo corridor', description: 'Invented.',
  dataset_version: 'v', provenance: 'SYNTHETIC_ASSET', default_rain_depth_mm: 20,
  default_budget_inr: 6000000,
  upgrades: example.intervention.options.map(({ selected: _s, reason: _r, ...option }) => option) as Area['upgrades'],
}
const CATALOGUE = {
  areas: [AREA, { ...AREA, area_id: 'engine_fixture_base', label: 'Test network', upgrades: [] }],
  presets: [{
    preset: 'storm', label: 'Storm (rain and wind)', description: '', rain_depth_mm: 25, duration_hours: 1,
    temperature_c: null, wind_speed_kmh: 80, aqi: null,
  }],
  defaults: {
    thresholds: {
      road_overflow_m3: 30, heat_stress_c: 35, heat_failure_c: 45,
      wind_gust_limit_kmh: 60, debris_capacity_reduction: 0.3,
    },
    repair_hours: { drain: 12, road: 4, power: 8 },
  },
}
const SENSITIVITY = {
  upgrade_ids: ['UPG-004'], service_loss_after: 11, strategy_ranking: ['exact_best'],
  variations: [{
    parameter: 'road_overflow_m3', change_percent: 25, value: 37.5, upgrade_ids: ['UPG-004'],
    service_loss_after: 11, selection_changed: false, ranking_changed: false,
  }],
  variation_percent: 25, stable: true, provenance: 'MODELLED_OUTPUT', note: '',
}

let onSimulate: () => Promise<Response>
let available = true
let tokenRequired = false
const COPILOT = {
  status: 'ok', answer: 'The Head drain ranks first.', message: null, unverified_numbers: [],
  run_id: example.run_id, scenario_id: example.scenario_id, limitations: [],
  tool_calls: [{ tool: 'get_ranked_assets', arguments: {}, result: {}, is_error: false }],
}
const posted = () => fetchMock.mock.calls
  .filter(([url]) => url === '/api/simulate')
  .map(([, init]) => JSON.parse(init.body))

beforeEach(() => {
  window.location.hash = ''
  onSimulate = async () => reply(example)
  available = true
  tokenRequired = false
  fetchMock.mockReset().mockImplementation(async (url: string) =>
    url === '/api/v1/areas' ? reply(CATALOGUE)
      : url === '/api/sensitivity' ? reply(SENSITIVITY)
        : url === '/api/copilot/status' ? reply({ available, message: available ? '' : 'No key.', token_required: tokenRequired })
          : url === '/api/copilot' ? reply(COPILOT) : onSimulate())
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const type = (label: RegExp | string, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
const go = (module: RegExp) => fireEvent.click(screen.getByRole('link', { name: module }))
const run = () => fireEvent.click(screen.getByRole('button', { name: 'Run simulation' }))
const ready = () => screen.findByTestId('scenario')

async function open(module?: RegExp) {
  render(<App />)
  await ready()
  if (module) go(module)
}

describe('shell', () => {
  it('shows the banner and the limitations panel in every module', async () => {
    await open()
    for (const name of [/Dashboard/, /Scenario simulator/, /Dependencies/, /Copilot/, /Adaptation/, /Impact report/]) {
      go(name)
      expect(screen.getByText('Screening-level prototype. Synthetic corridor data. Not a forecast.',
        { selector: '.banner' })).toBeTruthy()
      const panel = screen.getByTestId('limitations')
      for (const limit of LIMITS) expect(panel.textContent).toContain(limit)
      expect(panel.textContent).toContain('Runoff coefficient used')
      expect(panel.textContent).toContain(VALIDATION_STATUS)
    }
  })

  it('runs the default scenario once and shares it between modules', async () => {
    await open()
    go(/Dependencies/)
    go(/Impact report/)
    expect(posted()).toEqual([{
      area_id: AREA.area_id,
      rainfall: { rain_depth_mm: 20, duration_hours: 1, source_class: 'USER_ASSUMPTION' },
      budget_inr: 6000000,
    }])
  })

  it('offers a retry when datasets cannot be loaded', async () => {
    fetchMock.mockImplementationOnce(() => Promise.reject(new TypeError('down')))
    render(<App />)
    fireEvent.click(await screen.findByRole('button', { name: 'Retry' }))
    expect(await ready()).toBeTruthy()
  })

  it('never substitutes saved results when the backend fails', async () => {
    onSimulate = () => Promise.reject(new TypeError('failed to fetch'))
    render(<App />)
    expect((await screen.findByRole('alert')).textContent).toContain('Cannot reach')
    expect(screen.queryByTestId('scenario')).toBeNull()
  })

  it('rejects a response in the wrong format', async () => {
    onSimulate = async () => reply({ status: 'COMPLETED' })
    render(<App />)
    expect((await screen.findByRole('alert')).textContent).toContain('does not match')
  })
})

describe('1 · dashboard', () => {
  it('shows the map, indicators, summaries and the five provenance classes', async () => {
    await open()
    expect(screen.getByRole('img', { name: 'Corridor map' })).toBeTruthy()
    expect(screen.getByText('Service loss (priority points)')).toBeTruthy()
    expect(screen.getByText('baseline · 11 with selected upgrades')).toBeTruthy()
    const legend = screen.getByRole('region', { name: 'Provenance legend' })
    expect(legend.querySelectorAll('li')).toHaveLength(5)
  })
})

describe('2 · simulator', () => {
  it('posts a preset with its hazards', async () => {
    await open(/Scenario simulator/)
    type('Scenario preset', 'storm')
    run()
    await ready()
    expect(posted().at(-1)).toMatchObject({
      preset: 'storm', wind_speed_kmh: 80, rainfall: { rain_depth_mm: 25 },
    })
    expect(posted().at(-1)).not.toHaveProperty('temperature_c')
  })

  it('posts only the assumptions that were changed', async () => {
    await open(/Scenario simulator/)
    type(/Temperature/, '46')
    type(/Road blocked at overflow/, '50')
    type(/Priority weight: clinic/, '12')
    fireEvent.click(screen.getByLabelText(/stress test/))
    type(/Rainfall intensity/, '40')
    run()
    await ready()
    expect(posted().at(-1)).toMatchObject({
      temperature_c: 46, climate_stress_test: true, thresholds: { road_overflow_m3: 50 },
      facility_weights: { clinic: 12 }, rainfall: { rain_depth_mm: 40 },
    })
    expect(posted().at(-1)).not.toHaveProperty('repair_hours')
    expect(posted().at(-1)).not.toHaveProperty('drainage')
  })

  it('blocks out-of-bounds input before calling the backend', async () => {
    await open(/Scenario simulator/)
    type(/Rain depth/, '900')
    type(/Duration/, '0')
    type(/Wind gust \(km\/h\)/, '-1')
    type(/Air quality/, 'abc')
    run()
    expect(screen.getByText('Must be at most 500.')).toBeTruthy()
    expect(screen.getByText('Must be more than 0.')).toBeTruthy()
    expect(screen.getByText('Must be at least 0.')).toBeTruthy()
    expect(screen.getByText('Enter a number.')).toBeTruthy()
    expect(posted()).toHaveLength(1)
  })

  it('warns when inputs no longer match the results and shows drain outputs', async () => {
    await open(/Scenario simulator/)
    expect(screen.getByRole('region', { name: 'Simulation outputs' }).textContent).toContain('Head drain')
    type(/Rain depth/, '90')
    expect(screen.getByText(/Inputs have changed/)).toBeTruthy()
  })
})

describe('3 · dependencies', () => {
  it('replays t0 to t3 and shows triggered dependencies and choke points', async () => {
    await open(/Dependencies/)
    fireEvent.click(within(screen.getByRole('group', { name: 'Replay' })).getByRole('button', { name: /^t0/ }))
    const before = () => screen.getByRole('group', { name: /^Before \(no upgrades\)/ })
    expect(within(before()).getByRole('button', { name: 'Clinic: normal' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Cascade events' }).textContent).toContain('Nothing has been triggered')

    fireEvent.click(screen.getByRole('button', { name: /^t3/ }))

    expect(within(before()).getByRole('button', { name: 'Clinic: lost' })).toBeTruthy()
    expect(screen.getByRole('region', { name: 'Impacts: Before' }).textContent).toContain('Clinic: lost (unreachable)')
    expect(screen.getByRole('region', { name: 'Cascade events' }).textContent).toContain('facility unreachable')
    expect(screen.getByRole('region', { name: 'Ranked choke points' }).querySelectorAll('li').length).toBeGreaterThan(0)
    expect(screen.getByRole('region', { name: 'Dependencies' }).querySelectorAll('tr.fired').length).toBeGreaterThan(0)
  })

  it('shows provenance for a selected asset', async () => {
    await open(/Dependencies/)
    fireEvent.click(screen.getAllByRole('button', { name: /^Head drain/ })[0])
    const detail = screen.getByRole('region', { name: 'Asset detail' })
    expect(within(detail).getByText('Synthetic')).toBeTruthy()
    expect(within(detail).getAllByText('Assumption').length).toBeGreaterThan(0)
  })
})

describe('5 · adaptation', () => {
  it('compares the three strategies and labels costs as estimates', async () => {
    await open(/Adaptation/)
    const table = screen.getByRole('region', { name: 'Strategy comparison' })
    expect(table.querySelectorAll('tbody tr')).toHaveLength(3)
    expect(table.textContent).toContain('estimate')
    expect(screen.getByRole('table', { name: 'Candidate interventions' }).querySelectorAll('tbody tr')).toHaveLength(10)
  })

  it('shows each cost with its range and whether the plan changes at low and high costs', async () => {
    await open(/Adaptation/)
    const candidates = screen.getByRole('table', { name: 'Candidate interventions' })
    expect(candidates.textContent).toContain('range ₹')
    const check = screen.getByRole('list', { name: 'Does the plan change with the assumptions?' })
    for (const scenario of example.intervention.cost_scenarios) {
      expect(check.textContent).toContain(scenario.label)
    }
    expect(check.querySelectorAll('li')).toHaveLength(2 + example.intervention.effect_scenarios.length)
  })

  it('posts the budget and chosen upgrades, and blocks a choice over budget', async () => {
    await open(/Adaptation/)
    type(/Budget/, '2000000')
    fireEvent.click(screen.getByLabelText('Choose the upgrades myself'))
    fireEvent.click(screen.getByLabelText(AREA.upgrades[0].label))
    fireEvent.click(screen.getByLabelText(AREA.upgrades[1].label))
    fireEvent.click(screen.getByRole('button', { name: 'Compare strategies' }))
    expect(screen.getByRole('alert').textContent).toContain('more than the budget')
    expect(posted()).toHaveLength(1)

    fireEvent.click(screen.getByLabelText(AREA.upgrades[1].label))
    fireEvent.click(screen.getByRole('button', { name: 'Compare strategies' }))
    await ready()
    expect(posted().at(-1)).toMatchObject({ budget_inr: 2000000, upgrade_ids: ['UPG-001'] })
  })
})

describe('nature-based portfolios', () => {
  const base = example as unknown as SimulateResponse
  const [first, ...rest] = base.intervention.options
  const withNature: SimulateResponse = {
    ...base,
    intervention: {
      ...base.intervention,
      options: [{ ...first, category: 'nature_based' }, ...rest],
      portfolios: base.intervention.portfolios.map((p) =>
        p.key === 'nature_only' ? { ...p, upgrade_ids: [] } : p),
    },
  }

  it('compares grey, nature-based and mixed plans and says when one restores nothing', () => {
    render(<Portfolios result={withNature} />)
    const table = screen.getByRole('region', { name: 'Grey and nature-based portfolios' })
    expect(table.querySelectorAll('tbody tr')).toHaveLength(3)
    expect(table.textContent).toContain('Benefit per ₹1 lakh')
    expect(table.textContent).toContain('no plan of this kind restores a service')
  })

  it('is left out when a dataset has no nature-based measure', () => {
    const { container } = render(<Portfolios result={base} />)
    expect(container.innerHTML).toBe('')
  })
})

describe('retrofit ranking and equity weighting', () => {
  it('ranks every upgrade', async () => {
    await open(/Adaptation/)
    const ranked = screen.getByRole('region', { name: 'Ranked retrofits' })
    expect(ranked.querySelectorAll('tbody tr')).toHaveLength(example.intervention.ranking.length)
    expect(ranked.textContent).toContain('Benefit per ₹1 lakh')
  })

  it('asks the backend to weight by people when the box is ticked', async () => {
    onSimulate = async () => reply({ ...example, equity: { ...example.equity, available: true } })
    await open(/Adaptation/)
    fireEvent.click(screen.getByLabelText(/Weight by people affected/))
    await vi.waitFor(() => expect(posted().at(-1)).toMatchObject({ equity_weighting: true }))
  })
})

describe('street map', () => {
  const base = example as unknown as SimulateResponse
  const real = base.network.assets.map((a) => ({
    ...a, provenance: 'REAL_SOURCE_GEOMETRY' as const, lat: 12.93 + a.y / 1e5, lon: 77.62 + a.x / 1e5,
  }))
  const map = (assets: SimulateResponse['network']['assets'] = real) => render(<AssetMap assets={assets} links={base.network.links} frame={base.baseline.frames[3]} />)
  const offline = (value: boolean) => vi.spyOn(window.navigator, 'onLine', 'get').mockReturnValue(!value)

  afterEach(() => vi.restoreAllMocks())

  it('is offered for mapped assets and can be swapped for the plan view', () => {
    offline(false)
    map()
    expect(screen.getByRole('region', { name: 'Street map of the corridor' })).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /Plan view/ }))
    expect(screen.getByRole('img', { name: 'Corridor map' })).toBeTruthy()
  })

  it('falls back to the plan view when offline', () => {
    offline(true)
    map()
    expect(screen.getByRole('img', { name: 'Corridor map' })).toBeTruthy()
    expect(screen.getByRole('button', { name: 'Street map' }).hasAttribute('disabled')).toBe(true)
  })

  it('never puts invented coordinates on real streets', () => {
    offline(false)
    map(base.network.assets)
    expect(screen.queryByRole('button', { name: 'Street map' })).toBeNull()
    expect(screen.getByRole('img', { name: 'Corridor map' })).toBeTruthy()
    expect(screen.getByRole('list', { name: 'Map legend' })).toBeTruthy()
  })
})

describe('dashboard demo flow', () => {
  const hero = () => screen.getByRole('region', { name: 'Scenario and impact summary' })

  it('shows disrupted roads, cut-off facilities and people affected from the result', async () => {
    await open(/Dashboard/)
    for (const key of ['blocked_road_count', 'lost_facility_count', 'people_affected']) {
      const metric = example.comparison.find((m) => m.key === key)!
      expect(hero().textContent).toContain(`${metric.baseline.toLocaleString('en-IN')} → ${metric.after.toLocaleString('en-IN')}`)
    }
  })

  it('re-runs the backend when the rain or budget slider is released', async () => {
    await open(/Dashboard/)
    const rain = screen.getByRole('slider', { name: 'Rain in one hour' })
    fireEvent.change(rain, { target: { value: '45' } })
    expect(posted()).toHaveLength(1)
    fireEvent.pointerUp(rain)
    await vi.waitFor(() => expect(posted().at(-1).rainfall.rain_depth_mm).toBe(45))
    await ready()
    const budget = screen.getByRole('slider', { name: 'Budget' })
    fireEvent.change(budget, { target: { value: '2500000' } })
    fireEvent.keyUp(budget)
    await vi.waitFor(() => expect(posted().at(-1).budget_inr).toBe(2500000))
  })

  it('walks through the storm, the cascade and the fix', async () => {
    await open(/Dashboard/)
    fireEvent.click(screen.getByRole('button', { name: /Start guided demo/ }))
    await ready()
    const guide = () => screen.getByRole('group', { name: 'Guided demo' })
    expect(guide().textContent).toContain('Step 1 of 3')
    fireEvent.click(within(guide()).getByRole('button', { name: 'Next' }))
    expect(guide().textContent).toContain('cascade')
    expect(within(hero()).getByRole('button', { name: /^t0/ }).getAttribute('aria-pressed')).toBe('true')
    fireEvent.click(within(guide()).getByRole('button', { name: 'Next' }))
    expect(guide().textContent).toContain('Step 3 of 3')
    expect(within(hero()).getByRole('button', { name: 'With upgrades' }).getAttribute('aria-pressed')).toBe('true')
    fireEvent.click(within(guide()).getByRole('button', { name: 'Finish' }))
    expect(screen.queryByRole('group', { name: 'Guided demo' })).toBeNull()
  })

  it('rings the asset on the map when a ranked upgrade is clicked', async () => {
    await open(/Dashboard/)
    const ranked = screen.getByRole('region', { name: 'Ranked retrofits' })
    expect(hero().querySelector('.focus-ring')).toBeNull()
    fireEvent.click(within(ranked).getAllByRole('button')[0])
    expect(hero().querySelector('.focus-ring')).toBeTruthy()
  })
})

describe('loading, error and fallback states', () => {
  it('says why a run failed and can try it again', async () => {
    let calls = 0
    onSimulate = async () => (++calls === 1 ? reply({ message: 'Engine stopped.' }, 500) : reply(example))
    render(<App />)
    const alert = await screen.findByRole('alert')
    expect(alert.textContent).toContain('Engine stopped.')
    fireEvent.click(within(alert).getByRole('button', { name: 'Try again' }))
    await ready()
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('says so when the backend is slow', async () => {
    vi.useFakeTimers()
    try {
      onSimulate = () => new Promise<Response>(() => {})
      render(<App />)
      await act(() => vi.advanceTimersByTimeAsync(0))
      expect(screen.queryByText(/slower than usual/)).toBeNull()
      await act(() => vi.advanceTimersByTimeAsync(5000))
      expect(screen.getByText(/slower than usual/)).toBeTruthy()
    } finally {
      vi.useRealTimers()
    }
  })

  it('keeps the page up when the 3D view breaks', () => {
    const quiet = vi.spyOn(console, 'error').mockImplementation(() => {})
    const Broken = (): never => { throw new Error('no WebGL') }
    render(<Safe3D><Broken /></Safe3D>)
    expect(screen.getByRole('status').textContent).toContain('3D view could not be shown')
    quiet.mockRestore()
  })

  it('lists every asset on the map with its source', async () => {
    await open(/Dashboard/)
    fireEvent.click(screen.getByText(/assets, their state and source/))
    const rows = screen.getByRole('table', { name: 'Assets on the map' }).querySelectorAll('tbody tr')
    expect(rows).toHaveLength(example.network.assets.length)
    rows.forEach((row) => expect(row.lastElementChild!.textContent).not.toBe(''))
  })
})

describe('6 · impact report', () => {
  it('reports access, water, recovery, route, assumptions and sensitivity', async () => {
    await open(/Impact report/)
    const baseline = screen.getByRole('region', { name: 'Baseline' }).textContent!
    for (const text of ['Runoff', 'm³', 'road segments blocked', 'Clinic', 'ambulance route', 'crew-hours']) {
      expect(baseline).toContain(text)
    }
    expect(screen.getByText('Not run for this report.')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Run sensitivity check' }))
    expect(await screen.findByText(/stay the same in every variation/)).toBeTruthy()
  })

  it('exports a self-contained report from the same result', () => {
    const result = example as unknown as SimulateResponse
    const html = reportHtml(result, AREA, null)
    expect(html).toContain(result.scenario_id)
    expect(html).toContain('Screening-level prototype. Synthetic corridor data. Not a forecast.')
    expect(html).toContain('not calibrated flood depths')
    expect(html).not.toMatch(/<script|https?:\/\//)
  })
})

describe('copilot', () => {
  it('asks about the scenario on screen and shows the tool calls', async () => {
    await open(/Copilot/)
    const button = screen.getByRole('button', { name: 'Which assets are most vulnerable?' }) as HTMLButtonElement
    await vi.waitFor(() => expect(button.disabled).toBe(false))
    fireEvent.click(button)
    const answer = await screen.findByTestId('copilot-answer')
    expect(answer.textContent).toContain('The Head drain ranks first.')
    expect(answer.textContent).toContain('get_ranked_assets')
    expect(answer.textContent).toContain('the same result as the dashboard')
    const sent = fetchMock.mock.calls.find(([url]) => url === '/api/copilot')!
    expect(JSON.parse(sent[1].body)).toEqual({
      question: 'Which assets are most vulnerable?', scenario: example.request,
    })
  })

  it('says when it is unavailable and leaves the rest working', async () => {
    available = false
    await open(/Copilot/)
    expect((await screen.findByText(/Copilot unavailable: No key\./)).textContent).toContain('All other modules work')
    expect((screen.getByRole('button', { name: 'Ask' }) as HTMLButtonElement).disabled).toBe(true)
    go(/Dashboard/)
    expect(screen.getAllByText(/Service loss/).length).toBeGreaterThan(0)
  })
})

describe('mapped-location dataset', () => {
  it('does not call its locations synthetic, and shows its own limitations', async () => {
    const real = { ...AREA, area_id: 'koramangala_80ft_real', label: 'Mapped', provenance: 'REAL_SOURCE_GEOMETRY' }
    fetchMock.mockImplementation(async (url: string) =>
      url === '/api/v1/areas' ? reply({ ...CATALOGUE, areas: [real] })
        : reply({ ...example, limitations: ['Only locations come from mapped sources.'] }))
    await open()
    expect(document.querySelector('.banner')!.textContent).toContain('Mapped locations, assumed engineering values')
    const panel = screen.getByTestId('limitations')
    expect(panel.textContent).toContain('Only locations come from mapped sources.')
    expect(panel.textContent).not.toContain('corridor data is synthetic')
  })
})

describe('copilot access code', () => {
  it('asks for the code only when the server needs one, and sends it', async () => {
    tokenRequired = true
    await open(/Copilot/)
    await screen.findByLabelText(/Demo access code/)
    type(/Demo access code/, 'open-sesame')
    const button = screen.getByRole('button', { name: 'Which assets are most vulnerable?' }) as HTMLButtonElement
    await vi.waitFor(() => expect(button.disabled).toBe(false))
    fireEvent.click(button)
    await screen.findByTestId('copilot-answer')
    const [, init] = fetchMock.mock.calls.find(([url]) => url === '/api/copilot')!
    expect(init.headers['X-Demo-Token']).toBe('open-sesame')
  })

  it('shows no code box when the server does not need one', async () => {
    await open(/Copilot/)
    await screen.findByRole('button', { name: 'Ask' })
    expect(screen.queryByLabelText(/Demo access code/)).toBeNull()
  })
})
