import { useCallback, useEffect, useState } from 'react'
import { getAreas, simulate, SimulateError, USE_MOCK } from './api/simulate'
import AssetDetail from './components/AssetDetail'
import Comparison from './components/Comparison'
import CorridorView from './components/CorridorView'
import InputForm from './components/InputForm'
import ProvenanceBadge from './components/ProvenanceBadge'
import Replay from './components/Replay'
import StepImpacts from './components/StepImpacts'
import { inr } from './format'
import type { Area, SimulateRequest, SimulateResponse } from './types'

export default function App() {
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [areas, setAreas] = useState<Area[] | null>(null)
  const [areasError, setAreasError] = useState<string | null>(null)
  const [areaId, setAreaId] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<SimulateError | null>(null)
  const [edited, setEdited] = useState(false)
  const [step, setStep] = useState(0)
  const [selected, setSelected] = useState<string | null>(null)

  const loadAreas = useCallback(async () => {
    setAreasError(null)
    try {
      const found = await getAreas()
      setAreas(found)
      setAreaId(found[0].area_id)
    } catch (e) {
      setAreasError(e instanceof SimulateError ? e.message : 'Could not load the datasets.')
    }
  }, [])

  useEffect(() => {
    void loadAreas()
  }, [loadAreas])

  function chooseArea(id: string) {
    setAreaId(id)
    setResult(null)
    setError(null)
    setSelected(null)
  }

  async function run(request: SimulateRequest) {
    setBusy(true)
    setError(null)
    setResult(null) // never leave an earlier scenario on screen as if it were this one
    setEdited(false)
    try {
      setResult(await simulate(request))
      setStep(0)
    } catch (e) {
      setError(e instanceof SimulateError ? e : new SimulateError('Simulation failed.'))
    } finally {
      setBusy(false)
    }
  }

  const area = areas?.find((a) => a.area_id === areaId)
  const asset = result?.network.assets.find((a) => a.asset_id === selected)
  const rain = result?.request.rainfall

  return (
    <main>
      <header>
        <h1>RetrofitIQ</h1>
        <p>Rainfall stress on a drainage and road corridor, before and after upgrades.</p>
      </header>

      {!areas && !areasError && <p className="notice" role="status">Loading datasets…</p>}
      {areasError && (
        <div className="notice warning" role="alert">
          <p>{areasError}</p>
          <button type="button" onClick={loadAreas}>Retry</button>
        </div>
      )}
      {areas && area && (
        <>
          <div className="card">
            <label>
              Corridor / dataset{' '}
              <select value={areaId} disabled={busy} onChange={(e) => chooseArea(e.target.value)}>
                {areas.map((a) => <option key={a.area_id} value={a.area_id}>{a.label}</option>)}
              </select>
            </label>
            <p className="hint">{area.description} <ProvenanceBadge value={area.provenance} /></p>
            {error?.fieldErrors.area_id && <p className="field-error">{error.fieldErrors.area_id}</p>}
          </div>
          <InputForm key={area.area_id} area={area} busy={busy} serverErrors={error?.fieldErrors ?? {}}
            onRun={run} onEdit={() => setEdited(true)} />
        </>
      )}

      {USE_MOCK && (
        <p className="notice">
          <strong>Mock mode.</strong> No backend is being called. Your inputs are not simulated.
        </p>
      )}
      {busy && <p className="notice" role="status">Running the simulation…</p>}
      {error && <p className="notice warning" role="alert">{error.message}</p>}

      {result && rain && (
        <>
          <p className="notice" data-testid="scenario">
            {USE_MOCK ? <strong>Saved example, not your scenario: </strong> : 'Showing results for '}
            {rain.rain_depth_mm} mm over {rain.duration_hours} h
            {rain.runoff_coefficient != null && `, runoff coefficient ${rain.runoff_coefficient}`}, budget{' '}
            {inr(result.request.budget_inr)} <ProvenanceBadge value={rain.source_class} />
          </p>
          {edited && (
            <p className="notice warning">
              Inputs have changed since these results. Run the simulation again to update them.
            </p>
          )}

          <Replay frames={result.baseline.frames} step={step} onStep={setStep} />
          <p className="hint">
            Schematic corridor, not a map. Assets{' '}
            {[...new Set(result.network.assets.map((a) => a.provenance))].map((p) => (
              <ProvenanceBadge key={p} value={p} />
            ))}{' '}
            · states <ProvenanceBadge value={result.baseline.frames[step].provenance} />. Select an asset for
            details.
          </p>
          <div className="pair">
            <CorridorView title="Before (no upgrades)" assets={result.network.assets}
              links={result.network.links} frame={result.baseline.frames[step]}
              selected={selected} onSelect={setSelected} />
            <CorridorView title="After (selected upgrades)" assets={result.network.assets}
              links={result.network.links} frame={result.after.frames[step]}
              selected={selected} onSelect={setSelected} />
          </div>
          <p className="legend">
            Lines: <span className="key road">road</span> <span className="key drain">drain flow</span>{' '}
            <span className="key dependency">dependency</span>
          </p>
          {asset && (
            <AssetDetail asset={asset} before={result.baseline.frames[step]}
              after={result.after.frames[step]} />
          )}
          <div className="pair">
            <StepImpacts title="Before" assets={result.network.assets} frame={result.baseline.frames[step]} />
            <StepImpacts title="After" assets={result.network.assets} frame={result.after.frames[step]} />
          </div>
          <Comparison result={result} />
          <section className="card">
            <h2>Assumptions and limitations</h2>
            <ul>
              {[...result.warnings, ...result.assumptions].map((text) => <li key={text}>{text}</li>)}
            </ul>
            <p className="hint">
              Run {result.run_id} · scenario {result.scenario_id} · model {result.model_version} · dataset{' '}
              {result.dataset_version}
            </p>
          </section>
        </>
      )}
    </main>
  )
}
