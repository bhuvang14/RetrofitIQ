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
import { activeHazards } from './modules/shared'
import Simulator from './modules/Simulator'
import { applyPreset, buildRequest, initialForm, type Form } from './scenario'
import type { Area, Catalogue, SimulateResponse } from './types'

const City3D = lazy(() => import('./components/City3D'))
const RiskMap = lazy(() => import('./components/RiskMap'))
const CAN_DRAW_3D = typeof WebGL2RenderingContext !== 'undefined'

export const MODULES = [
  { id: 'dashboard', label: '1 · Dashboard' },
  { id: 'simulator', label: '2 · Scenario simulator' },
  { id: 'dependencies', label: '3 · Dependencies' },
  { id: 'copilot', label: '4 · Copilot' },
  { id: 'adaptation', label: '5 · Adaptation' },
  { id: 'report', label: '6 · Impact report' },
] as const

type ModuleId = (typeof MODULES)[number]['id']

const fromHash = (): ModuleId =>
  MODULES.find((m) => `#${m.id}` === window.location.hash)?.id ?? 'dashboard'

/** One scenario and one result, shared by every module. */
export default function App() {
  const [module, setModule] = useState<ModuleId>(fromHash)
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
    setBusy(true)
    setError(null)
    setResult(null) // never leave an earlier scenario on screen as if it were this one
    setEdited(false)
    try {
      const answer = await simulate(request)
      if (id === latest.current) setResult(answer)
    } catch (e) {
      if (id !== latest.current) return
      const failure = e instanceof SimulateError ? e : new SimulateError('Simulation failed.')
      setError(failure.message)
      setErrors(Object.fromEntries(
        Object.entries(failure.fieldErrors).map(([key, message]) => [key.split('.').pop()!, message]),
      ))
    } finally {
      if (id === latest.current) setBusy(false)
    }
  }, [])

  const choose = useCallback((area: Area, known: Catalogue) => {
    const next = initialForm(area, known)
    setAreaId(area.area_id)
    setForm(next)
    void run(next, area, known)
  }, [run])

  const load = useCallback(async () => {
    setCatalogueError(null)
    try {
      const found = await getCatalogue()
      setCatalogue(found)
      choose(found.areas[0], found)
    } catch (e) {
      setCatalogueError(e instanceof SimulateError ? e.message : 'Could not load the datasets.')
    }
  }, [choose])

  useEffect(() => {
    void load()
  }, [load])

  useEffect(() => {
    const follow = () => setModule(fromHash())
    window.addEventListener('hashchange', follow)
    return () => window.removeEventListener('hashchange', follow)
  }, [])

  const area = catalogue?.areas.find((a) => a.area_id === areaId)
  const change = (next: Form) => {
    setForm(next)
    setErrors({})
    setEdited(true)
  }
  const submit = () => {
    if (form && area && catalogue) void run(form, area, catalogue)
  }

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
  // the 3D screen stays up, dimmed and marked as updating, while the next run is calculated
  if (result) previous.current = result
  const onScreen = result ?? (busy ? previous.current : null)

  const hasScene = result?.request.area_id === 'koramangala_80ft_real'
  const picture = (shown: SimulateResponse) => CAN_DRAW_3D && shown.request.area_id === 'koramangala_80ft_real' && (
    <Suspense fallback={<p className="notice" role="status">Loading the 3D view…</p>}>
      <City3D result={shown} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} plain />
    </Suspense>
  )

  return (
    <>
      <div className="banner">{bannerText(area)}</div>
      <main>
        <header>
          <h1>RetrofitIQ</h1>
          <p>Climate stress screening for one infrastructure corridor, before and after upgrades.</p>
        </header>
        <nav className="modules" aria-label="Modules">
          {MODULES.map((m) => (
            <a key={m.id} href={`#${m.id}`} aria-current={module === m.id ? 'page' : undefined}
              onClick={() => setModule(m.id)}>
              {m.label}
            </a>
          ))}
        </nav>
        <Limitations assumptions={result?.assumptions} limits={result?.limitations} />

        {!catalogue && !catalogueError && <p className="notice" role="status">Loading datasets…</p>}
        {catalogueError && (
          <div className="notice warning" role="alert">
            <p>{catalogueError}</p>
            <button type="button" onClick={load}>Retry</button>
          </div>
        )}
        {USE_MOCK && (
          <p className="notice"><strong>Mock mode.</strong> No backend is being called. Your inputs are not simulated.</p>
        )}

        {catalogue && area && form && (
          <>
            <div className="card">
              <label>
                Corridor / dataset{' '}
                <select value={areaId} disabled={busy}
                  onChange={(e) => choose(catalogue.areas.find((a) => a.area_id === e.target.value)!, catalogue)}>
                  {catalogue.areas.map((a) => <option key={a.area_id} value={a.area_id}>{a.label}</option>)}
                </select>
              </label>
              <p className="hint">{area.description} <ProvenanceBadge value={area.provenance} /></p>
            </div>
            {busy && <p className="notice" role="status">Running the simulation…</p>}
            {error && <p className="notice warning" role="alert">{error}</p>}
            {result && (
              <p className="notice" data-testid="scenario">
                {USE_MOCK ? <strong>Saved example, not your scenario: </strong> : 'Showing results for '}
                {result.request.rainfall.rain_depth_mm} mm over {result.request.rainfall.duration_hours} h, hazards:{' '}
                {activeHazards(result)}, budget {inr(result.request.budget_inr)}{' '}
                <ProvenanceBadge value="USER_ASSUMPTION" />
              </p>
            )}
            {edited && result && (
              <p className="notice warning">
                Inputs have changed since these results. Run the simulation again to update them.
              </p>
            )}

            {module === 'simulator' && onScreen && picture(onScreen)}
            {module === 'simulator' && (
              <Simulator form={form} catalogue={catalogue} errors={errors} busy={busy} result={result}
                onChange={change} onRun={submit} />
            )}
            {module === 'adaptation' && onScreen && (
              <AdaptationOverview result={onScreen} busy={busy} onUpgrades={pickUpgrades} />
            )}
            {module === 'adaptation' && (
              <Adaptation area={area} form={form} errors={errors} busy={busy} result={result}
                onChange={change} onRun={submit} />
            )}
            {onScreen && module === 'dashboard' && (
              <Dashboard result={onScreen} busy={busy} onScenario={pickScenario} onUpgrades={pickUpgrades} />
            )}
            {result && module === 'copilot' && (
              <div className={CAN_DRAW_3D && hasScene ? 'split' : ''}>
                {picture(result)}
                <aside className="assistant" aria-label="Copilot">
                  <Copilot key={result.run_id} result={result} />
                </aside>
              </div>
            )}
            {result && module === 'dependencies' && (
              <>
                <CascadeStages result={result} />
                <Dependencies result={result} />
              </>
            )}
            {result && module === 'report' && (
              <>
                {hasScene && (
                  <Suspense fallback={<p className="notice" role="status">Loading the map…</p>}>
                    <RiskMap result={result} />
                  </Suspense>
                )}
                <Report key={result.scenario_id} result={result} area={area} />
              </>
            )}
          </>
        )}
      </main>
    </>
  )
}
