import type { Provenance } from '../types'

const LABELS: Record<Provenance, string> = {
  REAL_SOURCE_GEOMETRY: 'Real source geometry',
  ESTIMATED_ATTRIBUTE: 'Estimated',
  SYNTHETIC_ASSET: 'Synthetic',
  USER_ASSUMPTION: 'Assumption',
  MODELLED_OUTPUT: 'Modelled',
}

export default function ProvenanceBadge({ value }: { value: Provenance }) {
  return (
    <span className={`badge badge-${value}`} title={value}>
      {LABELS[value]}
    </span>
  )
}
