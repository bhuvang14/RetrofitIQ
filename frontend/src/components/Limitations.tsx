/** Assumptions and limitations, reachable from every module. */
export const LIMITS = [
  'The corridor data is synthetic; only the road name is real.',
  'Capacities and drainage directions are assumed, not surveyed.',
  'Costs in INR are illustrative and unverified.',
  'Road blocking uses a proxy rule, not flood depth or extent.',
  'The power layout is synthetic.',
  'The model has not been validated against observations.',
  'Outputs are not calibrated flood depths, surveyed municipal data, verified costs or live warnings.',
]

export const VALIDATION_STATUS =
  'Not validated. Public flood reports found for the 80 Feet Road area name neighbourhoods or a wide radius, ' +
  'too coarse to confirm or refute which drains and roads the model flags. See docs/validation.md.'

export const bannerText = (area?: { provenance: string }) =>
  area?.provenance === 'SYNTHETIC_ASSET'
    ? 'Screening-level prototype. Synthetic corridor data. Not a forecast.'
    : 'Screening-level prototype. Mapped locations, assumed engineering values. Not a forecast.'

interface Props {
  assumptions?: string[]
  /** the result's own limitations; the synthetic-data list until there is a result */
  limits?: string[]
}

export default function Limitations({ assumptions = [], limits = LIMITS }: Props) {
  return (
    <details className="limitations" data-testid="limitations">
      <summary>Assumptions and limitations</summary>
      <h3>Limitations</h3>
      <ul>{limits.map((text) => <li key={text}>{text}</li>)}</ul>
      <h3>Validation status</h3>
      <p>{VALIDATION_STATUS}</p>
      {assumptions.length > 0 && (
        <>
          <h3>Assumptions used in this run</h3>
          <ul>{assumptions.map((text) => <li key={text}>{text}</li>)}</ul>
        </>
      )}
    </details>
  )
}
