export const inr = (value: number) => `₹${value.toLocaleString('en-IN')}`

export const number = (value: number) => value.toLocaleString('en-IN', { maximumFractionDigits: 2 })

/** Rupees in lakh or crore, for large costs. */
export const money = (rupees: number) => rupees >= 10_000_000
  ? `₹${+(rupees / 10_000_000).toFixed(2)} crore`
  : `₹${+(rupees / 100_000).toFixed(1)} lakh`

/** "range ₹65 lakh to ₹1.88 crore", or nothing when only one figure is known. */
export const costRange = (cost: { cost_low_inr: number; cost_high_inr: number }) =>
  cost.cost_low_inr === cost.cost_high_inr
    ? ''
    : `range ${money(cost.cost_low_inr)} to ${money(cost.cost_high_inr)}`
