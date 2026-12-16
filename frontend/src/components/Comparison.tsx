import { inr, number } from '../format'
import type { SimulateResponse } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

export default function Comparison({ result }: { result: SimulateResponse }) {
  const { intervention, comparison } = result

  return (
    <>
      <section className="card">
        <h2>Upgrades within budget</h2>
        <p>
          Budget {inr(intervention.budget_inr)} · spent {inr(intervention.spent_inr)} · remaining{' '}
          {inr(intervention.remaining_inr)}
        </p>
        <p className="hint">Selection method: {intervention.selection_method}</p>
        {!intervention.options.some((o) => o.selected) && <p>No upgrade selected, so before and after match.</p>}
        <table>
          <thead>
            <tr><th>Upgrade</th><th>Cost</th><th>Decision</th></tr>
          </thead>
          <tbody>
            {intervention.options.map((option) => (
              <tr key={option.upgrade_id}>
                <td>{option.label}</td>
                <td>{inr(option.cost_inr)} <ProvenanceBadge value={option.cost_provenance} /></td>
                <td>{option.selected ? '✓ Selected' : 'Not selected'}: {option.reason}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="card">
        <h2>Before and after</h2>
        <p className="hint">
          Upgrades are chosen to reduce service loss, not overflow. A protected drain passes more water
          on, so total overflow can rise downstream.
        </p>
        <table>
          <thead>
            <tr><th>Measure</th><th>Before</th><th>After</th><th>Change</th><th>Source</th></tr>
          </thead>
          <tbody>
            {comparison.map((metric) => (
              <tr key={metric.key}>
                <td>{metric.label}{metric.unit ? ` (${metric.unit})` : ''}</td>
                <td>{number(metric.baseline)}</td>
                <td>{number(metric.after)}</td>
                <td>{metric.delta > 0 ? '+' : ''}{number(metric.delta)}</td>
                <td><ProvenanceBadge value={metric.provenance} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  )
}
