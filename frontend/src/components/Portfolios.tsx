import { money, number } from '../format'
import type { SimulateResponse } from '../types'

/** Best plan using only grey works, only nature-based measures, or both. */
export default function Portfolios({ result }: { result: SimulateResponse }) {
  const { options, portfolios } = result.intervention
  if (!options.some((o) => o.category === 'nature_based')) return null
  const names = new Map(options.map((o) => [o.upgrade_id, o.label]))
  return (
    <section className="card scroll" aria-label="Grey and nature-based portfolios">
      <h2>Grey, nature-based or mixed</h2>
      <table>
        <thead>
          <tr><th>Allowed measures</th><th>Best plan</th><th>Cost (estimate)</th><th>Service loss</th>
            <th>Drain overflow (m³)</th><th>Benefit per ₹1 lakh</th></tr>
        </thead>
        <tbody>
          {portfolios.map((p) => (
            <tr key={p.key}>
              <td>{p.label}</td>
              <td>{p.upgrade_ids.length ? p.upgrade_ids.map((id) => names.get(id) ?? id).join('; ') : 'none: no plan of this kind restores a service'}</td>
              <td>{money(p.cost_inr)}</td>
              <td>{number(p.service_loss_after)}</td>
              <td>{number(p.overflow_volume_m3)}</td>
              <td>{p.benefit_per_lakh_inr}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="hint">The best plan has the least service loss, then the lowest cost. Overflow is shown because a
        measure can reduce water without restoring a service.</p>
    </section>
  )
}
