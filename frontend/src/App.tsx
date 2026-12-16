import { useState } from 'react'
import { EXAMPLE, simulate, SimulateError, USE_MOCK } from './api/simulate'
import AssetDetail from './components/AssetDetail'
import Comparison from './components/Comparison'
import CorridorView from './components/CorridorView'
import InputForm from './components/InputForm'
import ProvenanceBadge from './components/ProvenanceBadge'
import Replay from './components/Replay'
import StepImpacts from './components/StepImpacts'
import { inr } from './format'
import type { SimulateRequest, SimulateResponse } from './types'

type Source = 'backend' | 'example'

export default function App() {
  const [result, setResult] = useState<SimulateResponse | null>(null)
  const [source, setSource] = useState<Source>('backend')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<SimulateError | null>(null)
  const [edited, setEdited] = useState(false)
  const [step, setStep] = useState(0)
  const [selected, setSelected] = useState<string | null>(null)

  function show(next: SimulateResponse, from: Source) {
    setResult(next)
    setSource(from)
    setError(null)
    setStep(0)
  }

  async function run(request: SimulateRequest) {
    setBusy(true)
    setError(null)
    setResult(null) // never leave an earlier scenario on screen as if it were this one
    setEdited(false)
    try {
      show(await simulate(request), USE_MOCK ? 'example' : 'backend')
    } catch (e) {
      setError(e instanceof SimulateError ? e : new SimulateError('Simulation failed.'))
    } finally {
      setBusy(false)
    }
  }

  const asset = result?.network.assets.find((a) => a.asset_id === selected)
  const rain = result?.request.rainfall

  return (
    <main>
      <header>
        <h1>RetrofitIQ</h1>
        <p>Rainfall stress on a drainage and road corridor, before and after upgrades.</p>
      </header>

      <InputForm defaults={EXAMPLE.request} busy={busy} serverErrors={error?.fieldErrors ?? {}}
        onRun={run} onEdit={() => setEdited(true)} />

      {USE_MOCK && (
        <p className="notice">
          <strong>Mock mode.</strong> No backend is being called. Your inputs are not simulated.
        </p>
      )}
      {busy && <p className="notice" role="status">Running the simulation…</p>}
      {error && (
        <div className="notice warning" role="alert">
          <p>{error.message}</p>
          <button type="button" onClick={() => show(EXAMPLE, 'example')}>Show saved example instead</button>
        </div>
      )}

      {result && rain && (
        <>
          <p className={`notice${source === 'example' ? ' warning' : ''}`} data-testid="scenario">
            {source === 'example' ? <strong>Saved example, not your scenario: </strong> : 'Showing results for '}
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
