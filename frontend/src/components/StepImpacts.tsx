import { number } from '../format'
import type { Asset, Frame } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

interface Props {
  title: string
  assets: Asset[]
  frame: Frame
}

/** Plain list of every asset the backend reports as not normal at this step. */
export default function StepImpacts({ title, assets, frame }: Props) {
  const affected = assets.flatMap((asset) => {
    const entry = frame.assets[asset.asset_id]
    if (!entry || (entry.state === 'normal' && !entry.reasons.length)) return []
    return [{ asset, entry }]
  })

  return (
    <section className="card" aria-label={`Impacts: ${title}`}>
      <h2>{title} <ProvenanceBadge value={frame.provenance} /></h2>
      {affected.length === 0 ? (
        <p>No assets affected at this step.</p>
      ) : (
        <ul>
          {affected.map(({ asset, entry }) => (
            <li key={asset.asset_id}>
              <strong>{asset.label}</strong>: {entry.state}
              {entry.reasons.length > 0 && ` (${entry.reasons.join(', ').replaceAll('_', ' ')})`}
              {entry.overflow_m3 ? `, overflow ${number(entry.overflow_m3)} m3` : ''}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
