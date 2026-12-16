import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { getCatalogue, simulate, SimulateError, USE_MOCK } from './api/simulate'
import AdaptationOverview from './components/AdaptationOverview'
import CascadeStages from './components/CascadeStages'
import Limitations, { bannerText } from './components/Limitations'
import ProvenanceBadge from './components/ProvenanceBadge'
import { inr } from './format'
import Adaptation from './modules/Adaptation'
import Copilot from './modules/Copilot'
import Dashboard from './modules/Dashboard'
import Dependencies from './modules/Dependencies'
import Report from './modules/Report'
import { activeHazards, metric } from './modules/shared'
import Simulator from './modules/Simulator'
import { applyPreset, buildRequest, initialForm, type Form } from './scenario'
import type { Area, Catalogue, SimulateResponse } from './types'

const City3D = lazy(() => import('./components/City3D'))
const RiskMap = lazy(() => import('./components/RiskMap'))
const CAN_DRAW_3D = typeof WebGL2RenderingContext !== 'undefined'

export const MODULES = [
  { id: 'dashboard', label: '1 · Dashboard', accent: 'blue', icon: '◒', summary: 'The corridor at a glance' },
  { id: 'simulator', label: '2 · Scenario simulator', accent: 'teal', icon: '⌁', summary: 'Compose climate pressure' },
  { id: 'dependencies', label: '3 · Dependencies', accent: 'violet', icon: '⌘', summary: 'Replay the cascade' },
  { id: 'copilot', label: '4 · Copilot', accent: 'coral', icon: '✦', summary: 'Ask with evidence' },
  { id: 'adaptation', label: '5 · Adaptation', accent: 'amber', icon: '↗', summary: 'Protect what matters' },
  { id: 'report', label: '6 · Impact report', accent: 'blue', icon: '▤', summary: 'Turn runs into decisions' },
] as const

type ModuleId = (typeof MODULES)[number]['id']
type RouteId = ModuleId | 'home'

const fromHash = (): RouteId => {
  const hash = window.location.hash.replace('#', '')
  if (hash === 'home' || !hash) return 'home'
  return MODULES.some((m) => m.id === hash) ? hash as ModuleId : 'home'
}

function moduleNumber(id: ModuleId) {
  return String(MODULES.findIndex((item) => item.id === id) + 1).padStart(2, '0')
}

function moduleMetric(id: ModuleId, result: SimulateResponse | null) {
  if (!result) return { value: '—', detail: 'Waiting for the first run' }
  if (id === 'dashboard') {
    const loss = metric(result, 'service_loss')
    return { value: `${loss.after}`, detail: 'service-loss points after upgrades' }
  }
  if (id === 'simulator') return { value: activeHazards(result), detail: 'active hazard vectors' }
  if (id === 'dependencies') return { value: `${result.dependencies.length}`, detail: 'directed dependencies in the graph' }
  if (id === 'copilot') return { value: 'Q&A', detail: 'about this run; needs an assistant key on the server' }
  if (id === 'adaptation') return { value: `${result.strategies.length}`, detail: 'strategies compared on this run' }
  return { value: `${result.comparison.length}`, detail: 'impact measures in the report' }
}

/** One scenario and one result, shared by every module. */
export default function App() {
  const [route, setRoute] = useState<RouteId>(fromHash)
  const [openModules, setOpenModules] = useState<ModuleId[]>(MODULES.map((module) => module.id))
  const [catalogue, setCatalogue] = useState<Catalogue | null>(null)
  const [catalogueError, setCatalogueError] = useState<string | null>(null)
  const [form, setForm] = useState<Form | null>(null)
  const [areaId, setAreaId] = useState('')
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [edited, setEdited] = useState(false)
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

  const choose = useCallback((area: Area, known: Catalogue) => {
    const next = initialForm(area, known)
    setAreaId(area.area_id); setForm(next); void run(next, area, known)
  }, [run])

  const load = useCallback(async () => {
    setCatalogueError(null)
    try {
      const found = await getCatalogue()
      setCatalogue(found); choose(found.areas[0], found)
    } catch (e) {
      setCatalogueError(e instanceof SimulateError ? e.message : 'Could not load the datasets.')
    }
  }, [choose])

  useEffect(() => { void load() }, [load])
  useEffect(() => {
    const follow = () => {
      const next = fromHash(); setRoute(next)
      if (next !== 'home') setOpenModules((opened) => opened.includes(next) ? opened : [...opened, next])
    }
    window.addEventListener('hashchange', follow)
    return () => window.removeEventListener('hashchange', follow)
  }, [])
  useEffect(() => {
    const escapeHome = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && route !== 'home') goHome()
    }
    window.addEventListener('keydown', escapeHome)
    return () => window.removeEventListener('keydown', escapeHome)
  }, [route])

  const area = catalogue?.areas.find((a) => a.area_id === areaId)
  const change = (next: Form) => { setForm(next); setErrors({}); setEdited(true) }
  const submit = () => { if (form && area && catalogue) void run(form, area, catalogue) }
  const openModule = (id: ModuleId) => {
    setOpenModules((opened) => opened.includes(id) ? opened : [...opened, id])
    setRoute(id)
    window.location.hash = id
  }
  const closeModule = (id: ModuleId) => {
    const remaining = openModules.filter((opened) => opened !== id)
    setOpenModules(remaining)
    if (route === id) {
      const next = remaining.at(-1) ?? 'home'
      setRoute(next)
      window.location.hash = next === 'home' ? 'home' : next
    }
  }
  const goHome = () => { setRoute('home'); window.location.hash = 'home' }

  // one press from the 3D view: a weather preset, or the ordinary rainfall it opened with
  const pickScenario = (key: string | null) => {
    if (!form || !area || !catalogue) return
    const preset = catalogue.presets.find((p) => p.preset === key)
    const next = {
      ...(preset ? applyPreset(form, preset) : { ...initialForm(area, catalogue), budget_inr: form.budget_inr }),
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

  // the 3D screens stay up, dimmed and marked as updating, while the next run is calculated
  if (result) previous.current = result
  const onScreen = result ?? (busy ? previous.current : null)
  const hasScene = result?.request.area_id === 'koramangala_80ft_real'
  const picture = (shown: SimulateResponse) => CAN_DRAW_3D && shown.request.area_id === 'koramangala_80ft_real' && (
    <Suspense fallback={<p className="notice" role="status">Loading the 3D view…</p>}>
      <City3D result={shown} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} plain />
    </Suspense>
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
          {onScreen && <AdaptationOverview result={onScreen} busy={busy} onUpgrades={pickUpgrades} />}
          <Adaptation area={area} form={form} errors={errors} busy={busy} result={result} onChange={change} onRun={submit} />
        </>
      )
    }
    if (id === 'dashboard' && onScreen) {
      return <Dashboard result={onScreen} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} />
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
          <Report key={result.scenario_id} result={result} area={area} />
        </>
      )
    }
    return null
  }

  return (
    <div className={`experience route-${route}`}>
      <div className="noise" aria-hidden="true" /><div className="aurora aurora-one" aria-hidden="true" /><div className="aurora aurora-two" aria-hidden="true" />
      <div className="banner"><span className="signal-dot" /> {bannerText(area)} <span className="banner-id">MODEL / {result?.model_version ?? '—'}</span></div>
      <main>
        <header className="masthead">
          <button className="wordmark" type="button" onClick={goHome}><span className="wordmark-mark">R</span><span>RETROFIT<span>IQ</span></span></button>
          <div className="masthead-center"><span className="live-pip" /> SCREENING PROTOTYPE <i /> {area?.label.toUpperCase() ?? 'NO DATASET'}</div>
          <div className="masthead-right"><span className="run-state">{result ? 'RESULTS READY' : busy ? 'RUNNING' : 'NO RESULTS'}</span></div>
        </header>

        {route === 'home' && (
          <section className="home-hero">
            <div className="hero-copy"><p className="micro-label">CLIMATE-RESILIENT INFRASTRUCTURE INTELLIGENCE</p><h1>Make the invisible<br /><em>legible.</em></h1><p className="hero-description">RetrofitIQ turns compound climate pressure into an explorable, evidence-first decision surface.</p><button className="primary-cta" type="button" onClick={() => openModule('simulator')}>Open scenario lab <span>↗</span></button></div>
            <div className="hero-orb" aria-hidden="true"><div className="orb-ring ring-one" /><div className="orb-ring ring-two" /><div className="orb-ring ring-three" /><div className="orb-core"><span>RX</span><small>01</small></div><span className="orb-caption orb-caption-a">RAIN / HEAT / WIND</span><span className="orb-caption orb-caption-b">DEPENDENCY FIELD</span></div>
          </section>
        )}

        <section className="workspace-head">
          <div className="module-identity"><span className="module-eyebrow">{route === 'home' ? '00 / COMMAND HOME' : `${moduleNumber(route)} / ${MODULES.find((item) => item.id === route)?.summary.toUpperCase()}`}</span><h2>{route === 'home' ? 'Your resilience workspaces.' : MODULES.find((item) => item.id === route)?.summary}</h2><p>{route === 'home' ? 'Open a module to move from signal to decision. Every surface below is powered by the same shared scenario.' : 'Switch modules without losing the scenario state or the thread of evidence.'}</p></div>
          <div className="telemetry"><span><b>{route === 'home' ? openModules.length : moduleNumber(route)}</b> / 06</span><span className="telemetry-line" /><span>{result ? `${result.network.assets.length} ASSETS · ${result.dependencies.length} LINKS` : 'LOADING DATA'}</span></div>
        </section>

        <nav className="workspace-tabs" aria-label="Open modules">
          <a className={`home-tab ${route === 'home' ? 'active' : ''}`} href="#home" onClick={(event) => { event.preventDefault(); goHome() }}>⌂ Home</a>
          {openModules.map((id) => <a key={id} className={`workspace-tab tab-${id} ${route === id ? 'active' : ''}`} href={`#${id}`} onClick={(event) => { event.preventDefault(); openModule(id) }}><span>{moduleNumber(id)}</span>{MODULES.find((item) => item.id === id)?.label.replace(/^\d+ · /, '')}<b aria-label={`Close ${id}`} onClick={(event) => { event.preventDefault(); event.stopPropagation(); closeModule(id) }}>×</b></a>)}
        </nav>

        <Limitations assumptions={result?.assumptions} limits={result?.limitations} />
        {!catalogue && !catalogueError && <p className="notice skeleton-notice" role="status"><span className="skeleton-line" /> Loading datasets…</p>}
        {catalogueError && <div className="notice warning" role="alert"><p>{catalogueError}</p><button type="button" onClick={load}>Retry</button></div>}
        {USE_MOCK && <p className="notice"><strong>Mock mode.</strong> No backend is being called. Your inputs are not simulated.</p>}

        {catalogue && area && form && (
          <>
            <div className="context-bar card"><label>Corridor / dataset <select value={areaId} disabled={busy} onChange={(e) => choose(catalogue.areas.find((a) => a.area_id === e.target.value)!, catalogue)}>{catalogue.areas.map((a) => <option key={a.area_id} value={a.area_id}>{a.label}</option>)}</select></label><p className="hint">{area.description} <ProvenanceBadge value={area.provenance} /></p></div>
            {busy && <p className="notice" role="status">Running the simulation…</p>}
            {error && <p className="notice warning" role="alert">{error}</p>}
            {result && <p className="notice scenario-strip" data-testid="scenario">{USE_MOCK ? <strong>Saved example, not your scenario: </strong> : 'Showing results for '}{result.request.rainfall.rain_depth_mm} mm over {result.request.rainfall.duration_hours} h, hazards: {activeHazards(result)}, budget {inr(result.request.budget_inr)} <ProvenanceBadge value="USER_ASSUMPTION" /></p>}
            {edited && result && <p className="notice warning">Inputs have changed since these results. Run the simulation again to update them.</p>}

            {route === 'home' && <>
              <section className="home-grid" aria-label="Module workspaces">
                {MODULES.map((item, index) => { const live = moduleMetric(item.id, result); return <button className={`module-card accent-${item.accent}`} type="button" key={item.id} onClick={() => openModule(item.id)}><span className="module-card-top"><span className="module-card-number">{moduleNumber(item.id)}</span><span className="module-card-icon">{item.icon}</span></span><span className="module-card-title">{item.label.replace(/^\d+ · /, '')}</span><span className="module-card-summary">{item.summary}</span><span className="module-card-metric">{live.value}</span><span className="module-card-detail">{live.detail}</span><span className="module-card-action">Open workspace <b>↗</b></span><span className="card-streak" style={{ transitionDelay: `${index * 45}ms` }} /></button> })}
              </section>
              <section className="home-preview"><div className="preview-heading"><span><span className="module-eyebrow">LIVE PREVIEW / DASHBOARD</span><h2>Situation room</h2></span><button type="button" onClick={() => openModule('dashboard')}>Expand dashboard ↗</button></div><div className="preview-dashboard">{renderModule('dashboard')}</div></section>
            </>}

            {route !== 'home' && <section className="module-stage" aria-label={`${route} workspace`}>
              <div className="stage-glow" aria-hidden="true" />
              <div className={`module-view module-view-${route}`}>{renderModule(route)}</div>
            </section>}
          </>
        )}
        <div className="scroll-hint"><span className="scroll-arrow">↓</span> Scroll to explore <span className="scroll-line" /></div>
        <footer className="footer"><span>RETROFIT<span>IQ</span> / SCENARIO {result?.scenario_id ?? '—'}</span><span>ENGINEERING FIRST · TRACEABLE BY DESIGN</span></footer>
      </main>
    </div>
  )
}
