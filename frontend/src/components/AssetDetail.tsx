import { number } from '../format'
import type { Asset, Frame } from '../types'
import ProvenanceBadge from './ProvenanceBadge'

interface Props {
  asset: Asset
  before: Frame
  after: Frame
}

function describe(frame: Frame, assetId: string) {
  const entry = frame.assets[assetId]
  if (!entry) return 'no data'
  const parts: string[] = [entry.state]
  if (entry.reasons.length) parts.push(entry.reasons.join(', ').replaceAll('_', ' '))
  if (entry.overflow_m3 != null) parts.push(`overflow ${number(entry.overflow_m3)} m3`)
  if (entry.utilisation != null) parts.push(`utilisation ${number(entry.utilisation)}`)
  return parts.join(' · ')
}

export default function AssetDetail({ asset, before, after }: Props) {
  return (
    <section className="card" aria-label="Asset detail">
      <h2>{asset.label} <ProvenanceBadge value={asset.provenance} /></h2>
      <p>Before: {describe(before, asset.asset_id)} <ProvenanceBadge value={before.provenance} /></p>
      <p>After: {describe(after, asset.asset_id)} <ProvenanceBadge value={after.provenance} /></p>
      <ul>
        {asset.attributes.map((a) => (
          <li key={a.name}>
            {a.name}: {a.value} {a.unit} <ProvenanceBadge value={a.provenance} />
          </li>
        ))}
      </ul>
    </section>
  )
}
