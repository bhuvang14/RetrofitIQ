import type { Asset, Frame, Link } from '../types'

interface Props {
  assets: Asset[]
  links: Link[]
  frame: Frame
}

const WIDTH = 560
const HEIGHT = 600
const PAD = 50
const LABEL_ROOM = 70 // facility names are drawn to the right of the node

/**
 * Plan view from the assets' coordinates, with no map tiles so it works offline.
 * Assets without coordinates are drawn beside what depends on them. Datasets with no
 * coordinates at all fall back to the schematic positions.
 */
function positions(assets: Asset[], links: Link[]) {
  const located = assets.filter((a) => a.lat != null && a.lon != null)
  const geographic = located.length > 0
  const raw = new Map(
    (geographic ? located : assets).map((a) => [a.asset_id, geographic ? [a.lon!, -a.lat!] : [a.x, a.y]]),
  )
  const xs = [...raw.values()].map((p) => p[0])
  const ys = [...raw.values()].map((p) => p[1])
  const scale = (value: number, all: number[], size: number) =>
    PAD + ((value - Math.min(...all)) / (Math.max(...all) - Math.min(...all) || 1)) * (size - 2 * PAD)
  const placed = new Map(
    [...raw].map(([id, [x, y]]) => [id, [scale(x, xs, WIDTH - LABEL_ROOM), scale(y, ys, HEIGHT)]]),
  )
  assets.filter((a) => !placed.has(a.asset_id)).forEach((asset, index) => {
    const near = links
      .filter((l) => l.from === asset.asset_id && placed.has(l.to))
      .map((l) => placed.get(l.to)!)
    const y = near.length ? near.reduce((sum, p) => sum + p[1], 0) / near.length : HEIGHT / 2
    placed.set(asset.asset_id, [PAD / 2 + index * 4, y + index * 24])
  })
  return { placed, geographic }
}

const FILL: Record<string, string> = {
  normal: '#e6f4ea', stressed: '#fff3cd', failed: '#ffd7d5', lost: '#ffd7d5', blocked: '#cf222e',
}

export default function CorridorMap({ assets, links, frame }: Props) {
  const { placed, geographic } = positions(assets, links)
  return (
    <figure className="card map">
      <figcaption>
        {!geographic ? 'Schematic view'
          : assets[0].provenance === 'REAL_SOURCE_GEOMETRY' ? 'Corridor plan view (mapped locations; links assumed)'
            : 'Corridor plan view (synthetic coordinates, not surveyed)'} ·{' '}
        {frame.label}
      </figcaption>
      <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} role="img" aria-label="Corridor map">
        {links.map((link) => {
          const from = placed.get(link.from)
          const to = placed.get(link.to)
          if (!from || !to) return null
          return (
            <line key={`${link.kind}-${link.from}-${link.to}`} className={`link link-${link.kind}`}
              x1={from[0]} y1={from[1]} x2={to[0]} y2={to[1]} />
          )
        })}
        {assets.map((asset) => {
          const [x, y] = placed.get(asset.asset_id)!
          const state = frame.assets[asset.asset_id]?.state ?? 'normal'
          const shape = { fill: FILL[state], stroke: state === 'normal' ? '#1a7f37' : '#82071e', strokeWidth: 2 }
          return (
            <g key={asset.asset_id} transform={`translate(${x} ${y})`}>
              <title>{`${asset.label}: ${state}`}</title>
              {asset.kind === 'facility' ? <rect x={-9} y={-9} width={18} height={18} {...shape} />
                : asset.kind === 'power' ? <polygon points="0,-10 10,8 -10,8" {...shape} />
                  : <circle r={asset.kind === 'drain' ? 7 : 6} {...shape} />}
              <text x={12} y={4}>
                {/* the locality after a comma would run off the edge */}
                {asset.kind === 'facility' || asset.kind === 'power' ? asset.label.split(',')[0] : asset.code}
                {state !== 'normal' && ` (${state})`}
              </text>
            </g>
          )
        })}
      </svg>
    </figure>
  )
}
