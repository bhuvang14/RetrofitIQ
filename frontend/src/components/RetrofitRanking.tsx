import { costRange, money, number } from '../format'
import type { SimulateResponse } from '../types'
import CategoryTag from './CategoryTag'
import ProvenanceBadge from './ProvenanceBadge'

/** Every upgrade on its own, best value first, and where it would rank with equity weighting switched. */
export default function RetrofitRanking({ result, onSelect }: {
  result: SimulateResponse
  /** given when the table is linked to a map: called with the upgrade's asset */
  onSelect?: (assetId: string) => void
}) {
  const { options, ranking } = result.intervention
  const { equity } = result
  const byId = new Map(options.map((o) => [o.upgrade_id, o]))
  const other = equity.enabled ? 'Rank unweighted' : 'Rank weighted by people'
  return (
    <section className="card scroll" aria-label="Ranked retrofits">
      <h2>Ranked retrofits</h2>
      <p className="hint">Each upgrade on its own, under this scenario. Ties in service terms are ordered by water kept
        off the street per rupee. A negative overflow figure means the upgrade sends more water downstream. Weighting by people affected is {equity.enabled ? 'on' : 'off'}.</p>
      <table>
        <thead>
          <tr><th>Rank</th><th>Upgrade</th><th>Cost (estimate)</th><th>Service loss avoided</th>
            <th>Benefit per ₹1 lakh</th><th>Overflow avoided (m³)</th>{equity.available && <th>{other}</th>}</tr>
        </thead>
        <tbody>
          {ranking.map((row) => {
            const option = byId.get(row.upgrade_id)
            if (!option) return null
            return (
              <tr key={row.upgrade_id}>
                <td>{row.rank}</td>
                <td>
                  {onSelect
                    ? <button type="button" className="link-button" title="Show on the map"
                        onClick={() => onSelect(option.target_asset_id)}>{option.label}</button>
                    : option.label} <CategoryTag category={option.category} />
                </td>
                <td>{money(option.cost_inr)} <ProvenanceBadge value={option.cost_provenance} />
                  {costRange(option) && <small className="cost-range">{costRange(option)}</small>}</td>
                <td>{number(row.benefit)}</td>
                <td>{row.benefit_per_lakh_inr}</td>
                <td>{number(row.overflow_reduced_m3)}</td>
                {equity.available && <td>{row.rank_other_weighting}</td>}
              </tr>
            )
          })}
        </tbody>
      </table>
      {equity.available && (
        <>
          <p>{equity.plan_changed
            ? 'Switching the weighting changes the best plan.'
            : 'Switching the weighting leaves the best plan the same.'}</p>
          <ul className="cost-check" aria-label="People assumed to rely on each facility">
            {equity.facilities.map((f) => (
              <li key={f.asset_id}>
                {f.label}: {number(f.people_served)} people (range {number(f.people_low)} to {number(f.people_high)}),
                weight {number(f.weight)} → {number(f.equity_weight)} <ProvenanceBadge value={f.provenance} />
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}
