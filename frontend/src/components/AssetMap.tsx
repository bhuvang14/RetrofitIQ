import { useEffect, useState } from 'react'
import type { Asset, Frame, Link } from '../types'
import CorridorMap from './CorridorMap'
import ProvenanceBadge from './ProvenanceBadge'
import { STATE_STYLE } from './mapStyle'
import StreetMap from './StreetMap'

interface Props {
  assets: Asset[]
  links: Link[]
  frame: Frame
  focus?: string | null
}

function useOnline() {
  const [online, setOnline] = useState(navigator.onLine)
  useEffect(() => {
    const update = () => setOnline(navigator.onLine)
    window.addEventListener('online', update)
    window.addEventListener('offline', update)
    return () => {
      window.removeEventListener('online', update)
      window.removeEventListener('offline', update)
    }
  }, [])
  return online
}

function Legend() {
  const shown = ['normal', 'stressed', 'failed', 'blocked']
  return (
    <ul className="map-legend" aria-label="Map legend">
      {shown.map((state) => (
        <li key={state}>
          <span className="swatch" style={{ background: STATE_STYLE[state].fill, borderColor: STATE_STYLE[state].stroke }} />
          {state === 'failed' ? 'Failed or service lost' : STATE_STYLE[state].label}
        </li>
      ))}
    </ul>
  )
}

/** Every asset in words, with where it came from: nothing depends on reading a colour. */
function AssetList({ assets, frame }: { assets: Asset[]; frame: Frame }) {
  return (
    <details className="card scroll asset-list">
      <summary>All {assets.length} assets, their state and source</summary>
      <table aria-label="Assets on the map">
        <thead><tr><th>Asset</th><th>State</th><th>Source</th></tr></thead>
        <tbody>
          {assets.map((a) => (
            <tr key={a.asset_id}>
              <td>{a.label}</td>
              <td>{STATE_STYLE[frame.assets[a.asset_id]?.state ?? 'normal'].label}</td>
              <td><ProvenanceBadge value={a.provenance} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </details>
  )
}

/**
 * A street basemap when online, the drawn plan view otherwise. Invented coordinates
 * are never put on real streets, so synthetic datasets always get the plan view.
 */
export default function AssetMap({ assets, links, frame, focus }: Props) {
  const mappable = assets.some((a) => a.provenance === 'REAL_SOURCE_GEOMETRY' && a.lat != null)
  const online = useOnline()
  const [plain, setPlain] = useState(false)
  const [failed, setFailed] = useState(false)
  const street = mappable && online && !plain && !failed
  const plan = <CorridorMap assets={assets} links={links} frame={frame} focus={focus} />
  if (!mappable) return <div className="asset-map">{plan}<Legend /><AssetList assets={assets} frame={frame} /></div>
  return (
    <div className="asset-map">
      <div className="map-switch" role="group" aria-label="Map background">
        <button type="button" aria-pressed={street} disabled={!online}
          onClick={() => { setPlain(false); setFailed(false) }}>Street map</button>
        <button type="button" aria-pressed={!street} onClick={() => setPlain(true)}>Plan view (works offline)</button>
      </div>
      {!online && <p role="status">You are offline, so the plan view is shown.</p>}
      {failed && <p role="status">The street map could not be loaded, so the plan view is shown.</p>}
      {street ? (
        <figure className="card street-figure">
          <figcaption>Mapped locations. Lines show which assets connect, not their real paths · {frame.label}</figcaption>
          <StreetMap assets={assets} links={links} frame={frame} focus={focus} onFail={() => setFailed(true)} />
        </figure>
      ) : plan}
      <Legend />
      <AssetList assets={assets} frame={frame} />
    </div>
  )
}
