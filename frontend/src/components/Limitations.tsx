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

export default function Limitations({ assumptions = [] }: { assumptions?: string[] }) {
  return (
    <details className="limitations" data-testid="limitations">
      <summary>Assumptions and limitations</summary>
      <h3>Limitations</h3>
      <ul>{LIMITS.map((text) => <li key={text}>{text}</li>)}</ul>
      {assumptions.length > 0 && (
        <>
          <h3>Assumptions used in this run</h3>
          <ul>{assumptions.map((text) => <li key={text}>{text}</li>)}</ul>
        </>
      )}
    </details>
  )
}
