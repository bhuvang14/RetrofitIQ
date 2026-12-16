import { money } from '../format'
import type { SimulateResponse } from '../types'

/** Whether the optimiser's plan survives other cost and nature-based effect assumptions. */
export default function CostCheck({ result }: { result: SimulateResponse }) {
  const { options, cost_scenarios, effect_scenarios } = result.intervention
  const names = new Map(options.map((o) => [o.upgrade_id, o.label]))
  return (
    <ul className="cost-check" aria-label="Does the plan change with the assumptions?">
      {[...cost_scenarios, ...effect_scenarios].map((s) => (
        <li key={s.label}>
          <strong>{s.label}:</strong>{' '}
          {s.plan_changed
            ? `the best plan changes to ${s.upgrade_ids.map((id) => names.get(id) ?? id).join(' + ') || 'no upgrade'} (${money(s.spent_inr)}).`
            : 'the best plan stays the same.'}
        </li>
      ))}
    </ul>
  )
}
