import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { getArea, getCatalogue, simulate, SimulateError, USE_MOCK } from './api/simulate'
import AdaptationOverview from './components/AdaptationOverview'
import CascadeStages from './components/CascadeStages'
import Safe3D from './components/Safe3D'
import Limitations, { bannerText } from './components/Limitations'
import ProvenanceBadge from './components/ProvenanceBadge'
import ProvenanceShare from './components/ProvenanceShare'
import { inr } from './format'
import Adaptation from './modules/Adaptation'
import Copilot from './modules/Copilot'
import Dashboard from './modules/Dashboard'
import Dependencies from './modules/Dependencies'
import { activeHazards } from './modules/shared'
import Simulator from './modules/Simulator'
import { hasScene as sceneFor } from './scene/useScene'
import { applyPreset, buildRequest, initialForm, type Form } from './scenario'
import type { Area, Catalogue, SimulateResponse } from './types'

const City3D = lazy(() => import('./components/City3D'))
const RiskMap = lazy(() => import('./components/RiskMap'))
const City = lazy(() => import('./modules/City'))
// the report pulls in React's static renderer for the download, so it loads when opened
const Report = lazy(() => import('./modules/Report'))
const CAN_DRAW_3D = typeof WebGL2RenderingContext !== 'undefined'

export const MODULES = [
  { id: 'dashboard', label: 'Dashboard', icon: '🌧', title: 'What happens to the neighbourhood?',
    help: 'Pick a type of weather, then press ▶ Play. Click a problem to fly to it.', next: 'Try your own weather' },
  { id: 'simulator', label: 'Scenario simulator', icon: '🌡', title: 'Make your own weather',
    help: 'Change the rain, wind or heat below, then press Run simulation.', next: 'See how failures spread' },
  { id: 'dependencies', label: 'Dependencies', icon: '🔗', title: 'How one failure leads to the next',
    help: 'Red means failed. Read the rows from left to right.', next: 'Ask a question about it' },
  { id: 'copilot', label: 'Copilot', icon: '💬', title: 'Ask about this result',
    help: 'Choose a ready-made question or type your own.', next: 'Find what to fix first' },
  { id: 'adaptation', label: 'Adaptation', icon: '🛠', title: 'What should we fix first?',
    help: 'Switch upgrades on and off and watch the loss change.', next: 'Get the report' },
  { id: 'report', label: 'Impact report', icon: '📄', title: 'Take the findings with you',
    help: 'See which buildings are near trouble, then download or print the report.', next: 'Start again' },
] as const

type ModuleId = (typeof MODULES)[number]['id']
type RouteId = ModuleId | 'home' | 'city'

const fromHash = (): RouteId => {
  const hash = window.location.hash.replace('#', '')
  if (hash === 'home' || hash === 'city') return hash
  return MODULES.find((m) => m.id === hash)?.id ?? 'dashboard'
}

const SLOW_AFTER_MS = 5000

// areas opened from the city map are remembered in this browser only; the server rebuilds them
const OPENED = 'retrofitiq.areas'
const opened = (): string[] => {
  try { return JSON.parse(localStorage.getItem(OPENED) ?? '[]') } catch { return [] }
}
const remember = (id: string) => {
  try { localStorage.setItem(OPENED, JSON.stringify([id, ...opened().filter((other) => other !== id)].slice(0, 8))) } catch { /* private mode */ }
}

/** One scenario and one result, shared by every module. */
export default function App() {
  const [route, setRoute] = useState<RouteId>(fromHash)
  const [catalogue, setCatalogue] = useState<Catalogue | null>(null)
  const [catalogueError, setCatalogueError] = useState<string | null>(null)
  const [form, setForm] = useState<Form | null>(null)
  const [areaId, setAreaId] = useState('')
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [edited, setEdited] = useState(false)
  const [slow, setSlow] = useState(false)
  const latest = useRef(0)
  const previous = useRef<SimulateResponse | null>(null)

  const run = useCallback(async (next: Form, area: Area, known: Catalogue) => {
    const { request, errors: found } = buildRequest(next, area, known)
    setErrors(found)
    if (!request) return
    const id = ++latest.current
    setBusy(true); setError(null); setResult(null); setEdited(false)
    try {
      const answer = await simulate(request)
      if (id === latest.current) setResult(answer)
    } catch (e) {
      if (id !== latest.current) return
      const failure = e instanceof SimulateError ? e : new SimulateError('Simulation failed.')
      setError(failure.message)
      setErrors(Object.fromEntries(Object.entries(failure.fieldErrors).map(([key, message]) => [key.split('.').pop()!, message])))
    } finally {
      if (id === latest.current) setBusy(false)
    }
  }, [])

  useEffect(() => {
    setSlow(false)
    if (!busy) return
    const timer = setTimeout(() => setSlow(true), SLOW_AFTER_MS)
    return () => clearTimeout(timer)
  }, [busy])

  const choose = useCallback((area: Area, known: Catalogue) => {
    const next = initialForm(area, known)
    setAreaId(area.area_id); setForm(next); void run(next, area, known)
  }, [run])

  const load = useCallback(async () => {
    setCatalogueError(null)
    try {
      const found = await getCatalogue()
      setCatalogue(found); choose(found.areas[0], found)
      const earlier = await Promise.allSettled(USE_MOCK ? [] : opened().map(getArea))
      const extra = earlier.flatMap((e) => (e.status === 'fulfilled' ? [e.value] : []))
      if (extra.length) setCatalogue((now) => now && { ...now, areas: [...now.areas, ...extra.filter((a) => !now.areas.some((b) => b.area_id === a.area_id))] })
    } catch (e) {
      setCatalogueError(e instanceof SimulateError ? e.message : 'Could not load the datasets.')
    }
  }, [choose])

  useEffect(() => { void load() }, [load])
  useEffect(() => {
    const follow = () => setRoute(fromHash())
    window.addEventListener('hashchange', follow)
    return () => window.removeEventListener('hashchange', follow)
  }, [])
  const area = catalogue?.areas.find((a) => a.area_id === areaId)
  const change = (next: Form) => { setForm(next); setErrors({}); setEdited(true) }
  const stage = useRef<HTMLElement>(null)
  const submit = () => {
    if (!form || !area || !catalogue) return
    void run(form, area, catalogue)
    stage.current?.scrollIntoView?.({ behavior: 'smooth' }) // back up to the picture that is about to change
  }
  const openModule = (id: RouteId) => {
    setRoute(id)
    window.location.hash = id
    document.documentElement.scrollTop = 0
  }

  // from the city map: add the area to the dashboard's list and show it
  const openArea = async (id: string) => {
    if (!catalogue) return
    const found = catalogue.areas.find((a) => a.area_id === id) ?? await getArea(id)
    const known = { ...catalogue, areas: [...catalogue.areas.filter((a) => a.area_id !== id), found] }
    remember(id)
    setCatalogue(known)
    choose(found, known)
    openModule('dashboard')
  }

  // one press from the 3D view: a weather preset, or the ordinary rainfall it opened with
  const pickScenario = (key: string | null) => {
    if (!form || !area || !catalogue) return
    const preset = catalogue.presets.find((p) => p.preset === key)
    const next = {
      ...(preset ? applyPreset(form, preset)
        : { ...initialForm(area, catalogue), budget_inr: form.budget_inr, equity: form.equity }),
      manual: false, chosen: [],
    }
    setForm(next)
    void run(next, area, catalogue)
  }

  const pickUpgrades = (ids: string[] | null) => {
    if (!form || !area || !catalogue) return
    const next = { ...form, manual: ids !== null, chosen: ids ?? [] }
    setForm(next)
    void run(next, area, catalogue)
  }

  const pickEquity = (equity: boolean) => {
    if (!form || !area || !catalogue) return
    const next = { ...form, equity }
    setForm(next)
    void run(next, area, catalogue)
  }

  // rainfall and budget from the dashboard sliders; a chosen plan is dropped, since it may no longer fit
  const adjust = (change: Partial<Form>) => {
    if (!form || !area || !catalogue) return
    const next = { ...form, ...change, manual: false, chosen: [] }
    setForm(next)
    void run(next, area, catalogue)
  }

  // the 3D screens stay up, dimmed and marked as updating, while the next run is calculated
  if (result) previous.current = result
  const onScreen = result ?? (busy ? previous.current : null)
  const hasScene = !!result && sceneFor(result.request.area_id)
  const picture = (shown: SimulateResponse) => CAN_DRAW_3D && sceneFor(shown.request.area_id) && (
    <Safe3D>
      <Suspense fallback={<p className="notice" role="status">Loading the 3D view…</p>}>
        <City3D result={shown} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} onArea={openArea} plain />
      </Suspense>
    </Safe3D>
  )

  const renderModule = (id: ModuleId) => {
    if (id === 'simulator' && form && catalogue) {
      return (
        <>
          {onScreen && picture(onScreen)}
          <Simulator form={form} catalogue={catalogue} errors={errors} busy={busy} result={result} onChange={change} onRun={submit} />
        </>
      )
    }
    if (id === 'adaptation' && form && area) {
      return (
        <>
          {onScreen && <AdaptationOverview result={onScreen} busy={busy} onUpgrades={pickUpgrades} onEquity={pickEquity} />}
          <Adaptation area={area} form={form} errors={errors} busy={busy} result={result} onChange={change} onRun={submit} />
        </>
      )
    }
    if (id === 'dashboard' && onScreen) {
      return (
        <Dashboard result={onScreen} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} onArea={openArea}
          onRain={(mm) => adjust({ rain_depth_mm: String(mm), preset: 'custom' })}
          onBudget={(rupees) => adjust({ budget_inr: String(rupees) })} />
      )
    }
    if (!result) return null
    if (id === 'copilot') {
      return (
        <div className={CAN_DRAW_3D && hasScene ? 'split' : ''}>
          {picture(result)}
          <aside className="assistant" aria-label="Copilot"><Copilot key={result.run_id} result={result} /></aside>
        </div>
      )
    }
    if (id === 'dependencies') {
      return (
        <>
          <CascadeStages result={result} />
          <Dependencies result={result} />
        </>
      )
    }
    if (id === 'report' && area) {
      return (
        <>
          {hasScene && (
            <Suspense fallback={<p className="notice" role="status">Loading the map…</p>}>
              <RiskMap result={result} />
            </Suspense>
          )}
          <Suspense fallback={<p className="notice" role="status">Loading the report…</p>}>
            <Report key={result.scenario_id} result={result} area={area} />
          </Suspense>
        </>
      )
    }
    return null
  }

  const at = MODULES.findIndex((item) => item.id === route)
  const page = MODULES[at]

  return (
    <div className={`experience route-${route}`}>
      <div className="banner">{bannerText(area)}</div>
      <header className="topbar">
        <a className="wordmark" href="#home" aria-label="Home" onClick={() => openModule('home')}>
          <span className="wordmark-mark">R</span><span>RETROFIT<span>IQ</span></span>
        </a>
        <nav aria-label="Screens">
          {MODULES.map((item, index) => (
            <a key={item.id} href={`#${item.id}`} aria-current={route === item.id ? 'page' : undefined}
              onClick={() => openModule(item.id)}>
              <span aria-hidden="true">{index + 1}</span> {item.label}
            </a>
          ))}
          <a href="#city" aria-current={route === 'city' ? 'page' : undefined}
            onClick={() => openModule('city')}>City map</a>
        </nav>
      </header>
      <main>
        {route === 'city' ? (
          <Suspense fallback={<p className="notice" role="status">Loading the city screen…</p>}><City onOpen={openArea} /></Suspense>
        ) : page ? (
          <div className="page-head">
            <h1>{page.title}</h1>
            <p>{page.help}</p>
          </div>
        ) : (
          <section className="welcome">
            <h1>See what a storm does to the neighbourhood, and what to fix first.</h1>
            <p>A screening tool for 80 Feet Road, Koramangala: real street and building outlines, assumed engineering values.</p>
            <div className="welcome-actions">
              <button className="primary-cta" type="button" onClick={() => openModule('dashboard')}>▶ Watch the storm</button>
              <button type="button" onClick={() => openModule('simulator')}>Try your own weather</button>
            </div>
            <div className="steps">
              {MODULES.map((item) => (
                <button type="button" className="step" key={item.id} onClick={() => openModule(item.id)}>
                  <span className="step-icon" aria-hidden="true">{item.icon}</span>
                  <strong>{item.title}</strong>
                  <span>{item.help}</span>
                </button>
              ))}
            </div>
          </section>
        )}

        {!catalogue && !catalogueError && <p className="notice" role="status">Loading datasets…</p>}
        {catalogueError && <div className="notice warning" role="alert"><p>{catalogueError}</p><button type="button" onClick={load}>Retry</button></div>}
        {USE_MOCK && <p className="notice"><strong>Mock mode.</strong> No backend is being called. Your inputs are not simulated.</p>}

        {catalogue && area && form && route !== 'city' && (
          <>
            {catalogue.areas.length > 1 && (
              <p className="picker"><label>Corridor / dataset <select value={areaId} disabled={busy} onChange={(e) => choose(catalogue.areas.find((a) => a.area_id === e.target.value)!, catalogue)}>{catalogue.areas.map((a) => <option key={a.area_id} value={a.area_id}>{a.label}</option>)}</select></label></p>
            )}
            {busy && <p className="notice" role="status">Running the simulation…</p>}
            {busy && slow && <p className="notice" role="status">Still working. The backend is slower than usual.</p>}
            {error && (
              <div className="notice warning" role="alert">
                <p>{error}</p>
                {form && area && <button type="button" onClick={() => void run(form, area, catalogue)}>Try again</button>}
              </div>
            )}
            {result && <p className="scenario-line" data-testid="scenario">{USE_MOCK ? <strong>Saved example, not your scenario: </strong> : 'Showing results for '}{result.request.rainfall.rain_depth_mm} mm over {result.request.rainfall.duration_hours} h, hazards: {activeHazards(result)}, budget {inr(result.request.budget_inr)} <ProvenanceBadge value="USER_ASSUMPTION" /></p>}
            {result && <ProvenanceShare summary={result.provenance_summary} />}
            {edited && result && <p className="notice warning">Inputs have changed since these results. Run the simulation again to update them.</p>}

            {page && (
              <>
                <section className="module-stage" ref={stage} aria-label={`${route} workspace`}>
                  {renderModule(page.id)}
                </section>
                <p className="next-step">
                  <button type="button" className="primary-cta" onClick={() => openModule(MODULES[(at + 1) % MODULES.length].id)}>
                    {page.next} →
                  </button>
                </p>
              </>
            )}

            <Limitations assumptions={result?.assumptions} limits={result?.limitations} />
            <p className="about-data">{area.description} <ProvenanceBadge value={area.provenance} /></p>
          </>
        )}
        <footer className="footer">
          <span>RetrofitIQ · a screening tool, not a forecast</span>
          <span>{result && route !== 'city' ? `Scenario ${result.scenario_id} · model ${result.model_version}` : ''}</span>
          <span className="credits">
            Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL).
            Drain layers from <a href="https://data.opencity.in/dataset/bengaluru-stormwater-drains-maps">OpenCity</a>.
            Drain costs from <a href="https://citizenmatters.in/cag-report-stormwater-drains-master-plan-encroachment/">Citizen Matters (2021)</a> and{' '}
            <a href="https://www.newslaundry.com/2023/12/15/2023/12/07/2022/09/13/bengaluru-floods-anatomy-of-a-drainage-system-gone-horribly-wrong">Newslaundry (2022)</a>;
            other costs are assumed.
          </span>
        </footer>
      </main>
    </div>
  )
}
