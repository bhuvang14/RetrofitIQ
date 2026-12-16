import { money } from '../format'
import type { SimulateResponse } from '../types'

/** Whether the optimiser's plan survives the low and high cost estimates. */
export default function CostCheck({ result }: { result: SimulateResponse }) {
  const { options, cost_scenarios } = result.intervention
  const names = new Map(options.map((o) => [o.upgrade_id, o.label]))
  return (
    <ul className="cost-check" aria-label="Does the plan change with cost?">
      {cost_scenarios.map((s) => (
        <li key={s.key}>
          <strong>{s.label}:</strong>{' '}
          {s.plan_changed
            ? `the best plan changes to ${s.upgrade_ids.map((id) => names.get(id) ?? id).join(' + ') || 'no upgrade'} (${money(s.spent_inr)}).`
            : 'the best plan stays the same.'}
        </li>
      ))}
    </ul>
  )
}
