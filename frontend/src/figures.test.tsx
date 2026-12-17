// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import example from '../../contracts/simulate-mock-response.json'
import AdaptationOverview from './components/AdaptationOverview'
import type { SimulateResponse } from './types'

afterEach(cleanup)

it('rounds weighted service loss, which is not a whole number', () => {
  const result = structuredClone(example) as unknown as SimulateResponse
  const loss = result.comparison.find((m) => m.key === 'service_loss')!
  Object.assign(loss, { baseline: 9.6, after: 2.743 })
  render(<AdaptationOverview result={result} busy={false} onUpgrades={() => {}} onEquity={() => {}} />)
  expect(screen.getByText('Loss avoided').nextSibling!.textContent).toBe('6.86')
})
