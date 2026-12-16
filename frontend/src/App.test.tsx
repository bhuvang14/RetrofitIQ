// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it } from 'vitest'
import App from './App'

afterEach(cleanup)

async function runDefault() {
  render(<App />)
  fireEvent.click(screen.getByRole('button', { name: 'Run simulation' }))
  await screen.findByRole('group', { name: 'Replay' })
}

const before = () => screen.getByRole('group', { name: /^Before \(no upgrades\)/ })
const after = () => screen.getByRole('group', { name: /^After \(selected upgrades\)/ })

describe('App against the mock', () => {
  it('replays t0 to t3 and shows the before/after difference', async () => {
    await runDefault()
    expect(within(before()).getByRole('button', { name: 'School: normal' })).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /^t3/ }))

    expect(within(before()).getByRole('button', { name: 'School: lost' })).toBeTruthy()
    expect(within(after()).getByRole('button', { name: 'School: normal' })).toBeTruthy()
  })

  it('says when changed inputs were not simulated', async () => {
    render(<App />)
    fireEvent.change(screen.getByLabelText('Rain depth (mm)'), { target: { value: '90' } })
    fireEvent.click(screen.getByRole('button', { name: 'Run simulation' }))

    expect((await screen.findByRole('alert')).textContent).toContain('not simulated')
  })

  it('shows provenance for a selected asset', async () => {
    await runDefault()
    fireEvent.click(within(before()).getByRole('button', { name: /^Drain 1/ }))

    const detail = screen.getByRole('region', { name: 'Asset detail' })
    expect(within(detail).getByText('Synthetic')).toBeTruthy()
    expect(within(detail).getAllByText('Assumption').length).toBeGreaterThan(0)
  })
})
