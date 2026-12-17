import type { ProvenanceSummary } from '../types'

/** How much of the network data behind a result we assumed ourselves. */
export default function ProvenanceShare({ summary }: { summary: ProvenanceSummary | null | undefined }) {
  if (!summary || summary.user_assumption_share === null) return null
  return (
    <p className="provenance-share" data-testid="provenance-share">
      <strong>{Math.round(summary.user_assumption_share * 100)}%</strong> of the {summary.total_values.toLocaleString('en-IN')} network
      input values behind this result are our assumptions (USER_ASSUMPTION), not sourced data.
    </p>
  )
}
