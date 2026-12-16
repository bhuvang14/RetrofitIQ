import type { Asset, Frame, Link } from '../types'

interface Props {
  title: string
  assets: Asset[]
  links: Link[]
  frame: Frame
  selected: string | null
  onSelect: (assetId: string) => void
}

function Shape({ kind }: { kind: Asset['kind'] }) {
  if (kind === 'facility') return <rect x={-32} y={-20} width={64} height={40} rx={4} />
  if (kind === 'drain') return <circle r={22} />
  if (kind === 'power') return <polygon points="0,-25 25,18 -25,18" />
  if (kind === 'entry') return <polygon points="-22,-18 22,0 -22,18" />
  return <rect x={-34} y={-13} width={68} height={26} rx={3} />
}

export default function CorridorView({ title, assets, links, frame, selected, onSelect }: Props) {
  const byId = new Map(assets.map((a) => [a.asset_id, a]))
  // fit whatever network the backend sends
  const width = Math.max(900, ...assets.map((a) => a.x + 80))
  const height = Math.max(390, ...assets.map((a) => a.y + 60))

  return (
    <figure className="card corridor">
      <figcaption>{title}</figcaption>
      <svg viewBox={`0 0 ${width} ${height}`} role="group" aria-label={`${title}, ${frame.label}`}>
        {links.map((link) => {
          const from = byId.get(link.from)
          const to = byId.get(link.to)
          if (!from || !to) return null
          return (
            <line key={`${link.kind}-${link.from}-${link.to}`} className={`link link-${link.kind}`}
              x1={from.x} y1={from.y} x2={to.x} y2={to.y} />
          )
        })}
        {assets.map((asset) => {
          const state = frame.assets[asset.asset_id]?.state ?? 'normal'
          const select = () => onSelect(asset.asset_id)
          // a drain can spill while its state is still normal, so say so
          const spilling = Boolean(frame.assets[asset.asset_id]?.overflow_m3)
          const note = state !== 'normal' ? state : spilling ? 'overflow' : null
          return (
            <g key={asset.asset_id} transform={`translate(${asset.x} ${asset.y})`}
              className={`node state-${state}${selected === asset.asset_id ? ' selected' : ''}`}
              role="button" tabIndex={0} aria-label={`${asset.label}: ${state}${spilling ? ', overflowing' : ''}`}
              onClick={select}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault()
                  select()
                }
              }}>
              <Shape kind={asset.kind} />
              <text className="node-id" y={5}>{asset.kind === 'entry' ? '' : asset.asset_id}</text>
              {/* text as well as colour, so state does not rely on colour alone */}
              {note && <text className="node-state" y={42}>{note}</text>}
            </g>
          )
        })}
      </svg>
    </figure>
  )
}
