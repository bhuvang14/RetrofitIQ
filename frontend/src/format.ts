export const inr = (value: number) => `₹${value.toLocaleString('en-IN')}`

export const number = (value: number) => value.toLocaleString('en-IN', { maximumFractionDigits: 2 })
