// The report body. The screen view and the downloaded file both render this from one result.
import Comparison from '../components/Comparison'
import { LIMITS } from '../components/Limitations'
import ProvenanceBadge from '../components/ProvenanceBadge'
import { number } from '../format'
import type { Area, SensitivityResponse, SimulateResponse } from '../types'
import { Strategies } from './Adaptation'
import { activeHazards, nameOf } from './shared'
import { bannerText } from '../components/Limitations'

interface Props {
  result: SimulateResponse
  area: Area
  sensitivity: SensitivityResponse | null
}

export default function ReportBody({ result, area, sensitivity }: Props) {
  const name = nameOf(result.network.assets)
  const sides = ['baseline', 'after'] as const
  const title = { baseline: 'Baseline', after: 'With selected upgrades' }

  return (
    <article>
      <p className="notice warning">
        <strong>{bannerText(area)}</strong>
      </p>
      <section className="card">
        <h2>Scenario</h2>
        {area.description && <p className="hint">{area.description}</p>}
        <p>
          {area.label} · hazards: {activeHazards(result)} · scenario {result.scenario_id} · model{' '}
          {result.model_version} · dataset {result.dataset_version} · validation:{' '}
          {result.validation_status.replace('_', ' ').toLowerCase()}
        </p>
        <table>
          <thead><tr><th>Input</th><th>Value</th><th>Unit</th><th>Provenance</th></tr></thead>
          <tbody>
            {result.inputs.map((i) => (
              <tr key={i.name}>
                <td>{i.name.replaceAll('_', ' ')}</td>
                <td>{i.value == null ? 'inactive' : String(i.value)}</td>
                <td>{i.unit}</td>
                <td><ProvenanceBadge value={i.provenance} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {sides.map((side) => {
        const water = result.drainage[side]
        const access = result.accessibility[side]
        const route = access.ambulance_route
        const recovery = result.recovery[side]
        return (
          <section className="card" key={side} aria-label={title[side]}>
            <h2>{title[side]} <ProvenanceBadge value="MODELLED_OUTPUT" /></h2>
            <h3>Runoff and overflow</h3>
            <p>
              Runoff {number(water.runoff_volume_m3)} m³ · discharged {number(water.discharged_m3)} m³ · stored{' '}
              {number(water.stored_m3)} m³ · overflow {number(water.overflow_m3)} m³
            </p>
            <h3>Assets affected ({result.affected_assets[side].length})</h3>
            <ul>
              {result.affected_assets[side].map((a) => (
                <li key={a.asset_id}>
                  {name(a.asset_id)}: {a.state}
                  {a.reasons.length > 0 && ` (${a.reasons.join(', ').replaceAll('_', ' ')})`}
                </li>
              ))}
            </ul>
            <h3>Road connectivity and facility access</h3>
            <p>{access.blocked_roads.length} road segments blocked (proxy rule).</p>
            <table>
              <thead><tr><th>Facility</th><th>Road access</th><th>Power</th><th>Service</th></tr></thead>
              <tbody>
                {access.facilities.map((f) => (
                  <tr key={f.asset_id}>
                    <td>{f.label}</td>
                    <td>{f.road_access ? 'yes' : 'no'}</td>
                    <td>{f.powered ? 'yes' : 'no'}</td>
                    <td>{f.lost ? 'lost' : 'available'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <h3>Illustrative ambulance route to the hospital</h3>
            {route == null ? <p>No hospital in this dataset.</p> : route.path ? (
              <p>{route.path.map(name).join(' → ')}</p>
            ) : (
              <p>No open route. Blocked on the usual route: {route.blocked_on_usual_route.map(name).join(', ')}.</p>
            )}
            <h3>Recovery time (assumed)</h3>
            <p>
              {recovery.items.length} assets to repair or clear · {number(recovery.crew_hours)} crew-hours in
              total · longest single job {number(recovery.longest_hours)} h
              {recovery.time_factor !== 1 && ` · air quality slows outdoor work ×${recovery.time_factor}`}{' '}
              <ProvenanceBadge value="USER_ASSUMPTION" />
            </p>
          </section>
        )
      })}

      {result.indicators.air_quality && (
        <section className="card">
          <h2>Service-pressure indicators</h2>
          <p>
            AQI {result.indicators.air_quality.aqi}: {result.indicators.air_quality.band} (
            {result.indicators.air_quality.band_source}). Assumed clinic demand ×
            {result.indicators.air_quality.clinic_demand_factor}. Physical assets are unaffected.
          </p>
        </section>
      )}

      <Strategies result={result} area={area} />
      <Comparison result={result} />

      <section className="card">
        <h2>Sensitivity (thresholds and costs ±25%)</h2>
        {sensitivity == null ? <p>Not run for this report.</p> : (
          <>
            <p>
              {sensitivity.stable
                ? 'The selected upgrades stay the same in every variation.'
                : 'The selected upgrades change under some variations.'}{' '}
              <ProvenanceBadge value={sensitivity.provenance} />
            </p>
            <table>
              <thead><tr><th>Assumption</th><th>Change</th><th>Selection</th><th>Service loss</th></tr></thead>
              <tbody>
                {sensitivity.variations.map((v) => (
                  <tr key={`${v.parameter}${v.change_percent}`}>
                    <td>{v.parameter.replaceAll('_', ' ')}</td>
                    <td>{v.change_percent > 0 ? '+' : ''}{v.change_percent}%</td>
                    <td>{v.selection_changed ? `changes to ${v.upgrade_ids.join(', ') || 'none'}` : 'same'}</td>
                    <td>{number(v.service_loss_after)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </section>

      <section className="card">
        <h2>Assumptions, provenance and limitations</h2>
        <ul>
          {[...new Set([...(result.limitations.length ? result.limitations : LIMITS), ...result.warnings, ...result.assumptions])].map(
            (text) => <li key={text}>{text}</li>,
          )}
        </ul>
      </section>
    </article>
  )
}
