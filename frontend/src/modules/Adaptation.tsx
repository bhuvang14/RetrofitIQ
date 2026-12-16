import Comparison from '../components/Comparison'
import ProvenanceBadge from '../components/ProvenanceBadge'
import { costRange, money, number } from '../format'
import type { Form } from '../scenario'
import type { Area, SimulateResponse } from '../types'
import { nameOf } from './shared'

interface Props {
  area: Area
  form: Form
  errors: Record<string, string>
  busy: boolean
  result: SimulateResponse | null
  onChange: (form: Form) => void
  onRun: () => void
}

export function Strategies({ result, area }: { result: SimulateResponse; area: Area }) {
  const labels = new Map(area.upgrades.map((u) => [u.upgrade_id, u.label]))
  return (
    <section className="card scroll" aria-label="Strategy comparison">
      <h2>Three strategies on the same scenario and budget</h2>
      <table>
        <thead>
          <tr><th>Strategy</th><th>Selected upgrades</th><th>Total cost (estimate)</th>
            <th>Service loss: baseline → upgraded</th><th>Modelled benefit</th><th>Benefit per ₹1 lakh</th></tr>
        </thead>
        <tbody>
          {result.strategies.map((s) => (
            <tr key={s.key}>
              <td>{s.label}</td>
              <td>{s.upgrade_ids.length ? s.upgrade_ids.map((id) => labels.get(id) ?? id).join('; ') : 'none'}</td>
              <td>{money(s.cost_inr)}</td>
              <td>{number(s.service_loss_baseline)} → {number(s.service_loss_after)}</td>
              <td>{number(s.benefit)} <ProvenanceBadge value="MODELLED_OUTPUT" /></td>
              <td>{s.benefit_per_lakh_inr}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export default function Adaptation({ area, form, errors, busy, result, onChange, onRun }: Props) {
  const name = result ? nameOf(result.network.assets) : (id: string) => id
  return (
    <>
      <h2>Adaptation and Optimisation Engine</h2>
      <form className="card" noValidate onSubmit={(e) => { e.preventDefault(); onRun() }}>
        <div className="form-grid">
          <label>
            Budget (₹)
            <input type="text" inputMode="decimal" value={form.budget_inr} aria-invalid={Boolean(errors.budget_inr)}
              onChange={(e) => onChange({ ...form, budget_inr: e.target.value })} />
            {errors.budget_inr && <span className="field-error">{errors.budget_inr}</span>}
          </label>
        </div>
        <label className="check">
          <input type="checkbox" checked={form.manual}
            onChange={(e) => onChange({ ...form, manual: e.target.checked })} />
          Choose the upgrades myself
        </label>
        <div className="scroll">
          <table aria-label="Candidate interventions">
            <thead>
              <tr>{form.manual && <th>Use</th>}<th>Intervention</th><th>Protects</th><th>Modelled effect</th>
                <th>Cost (estimate)</th></tr>
            </thead>
            <tbody>
              {area.upgrades.map((u) => (
                <tr key={u.upgrade_id}>
                  {form.manual && (
                    <td>
                      <input type="checkbox" aria-label={u.label} checked={form.chosen.includes(u.upgrade_id)}
                        onChange={(e) => onChange({
                          ...form,
                          chosen: e.target.checked
                            ? [...form.chosen, u.upgrade_id]
                            : form.chosen.filter((id) => id !== u.upgrade_id),
                        })} />
                    </td>
                  )}
                  <td>{u.label}</td>
                  <td>{name(u.target_asset_id)}</td>
                  <td>{EFFECTS[result?.network.assets.find((a) => a.asset_id === u.target_asset_id)?.kind ?? 'drain']}</td>
                  <td title={u.cost_basis}>{money(u.cost_inr)} <ProvenanceBadge value={u.cost_provenance} />{costRange(u) && <small className="cost-range">{costRange(u)}</small>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {area.upgrades.length === 0 && <p>This dataset has no upgrade options.</p>}
        {errors.upgrade_ids && <p className="field-error" role="alert">{errors.upgrade_ids}</p>}
        <div className="actions">
          <button type="submit" disabled={busy}>{busy ? 'Running…' : 'Compare strategies'}</button>
        </div>
      </form>
      {result && (
        <>
          <Strategies result={result} area={area} />
          <Comparison result={result} />
        </>
      )}
    </>
  )
}

const EFFECTS: Record<string, string> = {
  drain: 'No capacity limit and no failure (optimistic)',
  road: 'Not blocked by drain overflow (does not clear fallen trees)',
  power: 'Does not fail from heat or wind',
  facility: 'Hardened',
  entry: 'Hardened',
}
