import type { Asset, Frame, Link } from '../types'
import { STATE_STYLE } from './mapStyle'

interface Props {
  assets: Asset[]
  links: Link[]
  frame: Frame
  /** asset to ring */
  focus?: string | null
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

const CHAR_WIDTH = 6.2 // average glyph at the map's 11px label size
type Box = [left: number, top: number, right: number, bottom: number]
type Spot = { dx: number; dy: number; anchor: 'start' | 'middle' | 'end' }

// Tried in order: beside the node, above or below it, then progressively further away.
const SPOTS: Spot[] = [0, -13, 13, -26, 26, -39, 39].flatMap((shift): Spot[] => [
  { dx: 12, dy: 4 + shift, anchor: 'start' },
  { dx: -12, dy: 4 + shift, anchor: 'end' },
  { dx: 0, dy: (shift > 0 ? 8 : -13) + shift, anchor: 'middle' },
])

const overlap = (a: Box, b: Box) =>
  Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]))

/** Mapped assets can sit almost on top of each other, so each label takes the clearest spot. */
function placeLabels(labels: { id: string; x: number; y: number; text: string }[]) {
  const taken: Box[] = labels.map(({ x, y }) => [x - 9, y - 9, x + 9, y + 9])
  return new Map(labels.map(({ id, x, y, text }) => {
    const width = text.length * CHAR_WIDTH
    let best: { spot: Spot; box: Box; cost: number } | undefined
    for (const spot of SPOTS) {
      const left = x + spot.dx - (spot.anchor === 'end' ? width : spot.anchor === 'middle' ? width / 2 : 0)
      const box: Box = [left, y + spot.dy - 9, left + width, y + spot.dy + 3]
      const outside = box[0] < 0 || box[1] < 0 || box[2] > WIDTH || box[3] > HEIGHT
      const cost = taken.reduce((sum, other) => sum + overlap(box, other), outside ? 1e6 : 0)
      if (!best || cost < best.cost) best = { spot, box, cost }
      if (cost === 0) break
    }
    taken.push(best!.box)
    return [id, best!.spot]
  }))
}

export default function CorridorMap({ assets, links, frame, focus }: Props) {
  const { placed, geographic } = positions(assets, links)
  const text = (asset: Asset) => {
    const state = frame.assets[asset.asset_id]?.state ?? 'normal'
    // long names do not fit beside their node, and everything here is in Koramangala
    const name = asset.kind === 'facility' || asset.kind === 'power' ? asset.label.split(',')[0].replace(/^Koramangala /, '') : asset.code
    return state === 'normal' ? name : `${name} (${state})`
  }
  // affected assets and named places get the nearest spots
  const rank = (a: Asset) => (frame.assets[a.asset_id]?.state ?? 'normal') !== 'normal' ? 0
    : a.kind === 'facility' || a.kind === 'power' ? 1 : 2
  const spots = placeLabels([...assets].sort((a, b) => rank(a) - rank(b)).map((a) => {
    const [x, y] = placed.get(a.asset_id)!
    return { id: a.asset_id, x, y, text: text(a) }
  }))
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
          const spot = spots.get(asset.asset_id)!
          const shape = { fill: STATE_STYLE[state].fill, stroke: STATE_STYLE[state].stroke, strokeWidth: 2 }
          return (
            <g key={asset.asset_id} transform={`translate(${x} ${y})`}>
              <title>{`${asset.label}: ${state}`}</title>
              {asset.asset_id === focus && <circle r={18} className="focus-ring" fill="none" stroke="#000" strokeWidth={3} />}
              {asset.kind === 'facility' ? <rect x={-9} y={-9} width={18} height={18} {...shape} />
                : asset.kind === 'power' ? <polygon points="0,-10 10,8 -10,8" {...shape} />
                  : <circle r={asset.kind === 'drain' ? 7 : 6} {...shape} />}
              <text x={spot.dx} y={spot.dy} textAnchor={spot.anchor}>{text(asset)}</text>
            </g>
          )
        })}
      </svg>
    </figure>
  )
}
