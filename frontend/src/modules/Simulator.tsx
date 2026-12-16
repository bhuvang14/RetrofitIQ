import ProvenanceBadge from '../components/ProvenanceBadge'
import { number } from '../format'
import { applyPreset, FACILITY_TYPES, type Form } from '../scenario'
import type { Catalogue, SimulateResponse, Thresholds } from '../types'
import { activeHazards, metric, nameOf } from './shared'

interface Props {
  form: Form
  catalogue: Catalogue
  errors: Record<string, string>
  busy: boolean
  result: SimulateResponse | null
  onChange: (form: Form) => void
  onRun: () => void
}

const THRESHOLDS: [keyof Thresholds, string][] = [
  ['road_overflow_m3', 'Road blocked at overflow (m³)'],
  ['heat_stress_c', 'Heat stress from (°C)'],
  ['heat_failure_c', 'Heat failure from (°C)'],
  ['wind_gust_limit_kmh', 'Wind gust limit (km/h)'],
  ['debris_capacity_reduction', 'Debris drain capacity loss (0–1)'],
]

export default function Simulator({ form, catalogue, errors, busy, result, onChange, onRun }: Props) {
  const depth = Number(form.rain_depth_mm)
  const duration = Number(form.duration_hours)
  const intensity = duration > 0 && Number.isFinite(depth / duration) ? +(depth / duration).toFixed(2) : ''

  const set = (patch: Partial<Form>) => onChange({ ...form, preset: 'custom', ...patch })

  function field(key: string, label: string, value: string, update: (v: string) => void) {
    return (
      <label key={key}>
        {label}
        <input type="text" inputMode="decimal" value={value} aria-invalid={Boolean(errors[key])}
          onChange={(e) => update(e.target.value)} />
        {errors[key] && <span className="field-error">{errors[key]}</span>}
      </label>
    )
  }
  const simple = (key: 'runoff_coefficient' | 'temperature_c' | 'wind_speed_kmh' | 'aqi' |
  'capacity_factor' | 'storage_factor', label: string) =>
    field(key, label, form[key], (v) => set({ [key]: v }))

  return (
    <>
      <h2>Climate Scenario Simulator</h2>
      <form className="card" noValidate onSubmit={(e) => { e.preventDefault(); onRun() }}>
        <p className="hint">
          Every input is an assumption <ProvenanceBadge value="USER_ASSUMPTION" />. Leave heat, wind or
          air quality blank to leave that hazard out.
        </p>
        <div className="form-grid">
          <label>
            Scenario preset
            <select value={form.preset} onChange={(e) => {
              const preset = catalogue.presets.find((p) => p.preset === e.target.value)
              onChange(preset ? applyPreset(form, preset) : { ...form, preset: 'custom' })
            }}>
              <option value="custom">Custom</option>
              {catalogue.presets.map((p) => <option key={p.preset} value={p.preset}>{p.label}</option>)}
            </select>
          </label>
          {field('rain_depth_mm', 'Rain depth (mm)', form.rain_depth_mm, (v) => set({ rain_depth_mm: v }))}
          {field('duration_hours', 'Duration (hours)', form.duration_hours, (v) => set({ duration_hours: v }))}
          <label>
            Rainfall intensity (mm/hour)
            <input type="text" inputMode="decimal" value={intensity}
              onChange={(e) => set({ rain_depth_mm: String(+(Number(e.target.value) * duration).toFixed(2)) })} />
          </label>
          {simple('runoff_coefficient', 'Runoff coefficient (optional)')}
          {simple('capacity_factor', 'Drain capacity multiplier')}
          {simple('storage_factor', 'Drain storage multiplier')}
          {simple('temperature_c', 'Temperature (°C)')}
          {simple('wind_speed_kmh', 'Wind gust (km/h)')}
          {simple('aqi', 'Air quality index (0–500)')}
        </div>
        <label className="check">
          <input type="checkbox" checked={form.climate_stress_test}
            onChange={(e) => onChange({ ...form, climate_stress_test: e.target.checked })} />
          Future-climate stress test: rainfall +20% (a what-if, not a projection)
        </label>

        <details>
          <summary>Editable thresholds, repair times and facility priorities</summary>
          <div className="form-grid">
            {THRESHOLDS.map(([key, label]) =>
              field(key, label, form.thresholds[key], (v) =>
                set({ thresholds: { ...form.thresholds, [key]: v } })))}
            {(['drain', 'road', 'power'] as const).map((key) =>
              field(key, `Repair hours per ${key}`, form.repair_hours[key], (v) =>
                set({ repair_hours: { ...form.repair_hours, [key]: v } })))}
            {FACILITY_TYPES.map((type) =>
              field(`weight_${type}`, `Priority weight: ${type.replace('_', ' ')}`,
                form.facility_weights[type] ?? '', (v) =>
                  set({ facility_weights: { ...form.facility_weights, [type]: v } })))}
          </div>
        </details>
        {Object.keys(errors).length > 0 && (
          <p className="field-error" role="alert">
            Fix the highlighted inputs. {errors.budget_inr && `Budget: ${errors.budget_inr}`}{' '}
            {errors.upgrade_ids}
          </p>
        )}
        <div className="actions">
          <button type="submit" disabled={busy}>{busy ? 'Running…' : 'Run simulation'}</button>
        </div>
      </form>

      {result && (
        <section className="card scroll" aria-label="Simulation outputs">
          <h2>Outputs of the last run <ProvenanceBadge value="MODELLED_OUTPUT" /></h2>
          <p>
            {activeHazards(result)} · scenario {result.scenario_id} · model {result.model_version} · the same
            inputs give the same result
          </p>
          <p>
            Service loss {number(metric(result, 'service_loss').baseline)} points ·{' '}
            {result.accessibility.baseline.blocked_roads.length} road segments blocked (proxy) · peak flow{' '}
            {number(result.drainage.baseline.peak_flow_m3s)} m³/s · runoff{' '}
            {number(result.drainage.baseline.runoff_volume_m3)} m³ · overflow{' '}
            {number(result.drainage.baseline.overflow_m3)} m³
          </p>
          <table>
            <thead>
              <tr><th>Drain</th><th>Inflow (m³)</th><th>Passed (m³)</th><th>Stored (m³)</th>
                <th>Overflow (m³)</th><th>Capacity (m³/s)</th></tr>
            </thead>
            <tbody>
              {result.drainage.baseline.drains.map((d) => (
                <tr key={d.asset_id}>
                  <td>{nameOf(result.network.assets)(d.asset_id)}</td>
                  <td>{number(d.inflow_m3)}</td><td>{number(d.passed_m3)}</td>
                  <td>{number(d.stored_m3)}</td><td>{number(d.overflow_m3)}</td>
                  <td>{d.capacity_m3s == null ? 'unbounded' : d.capacity_m3s}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  )
}
