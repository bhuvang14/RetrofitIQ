// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import example from '../../contracts/simulate-mock-response.json'
import App from './App'

const fetchMock = vi.fn()
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

beforeEach(() => {
  fetchMock.mockReset().mockImplementation(async () => reply(example))
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const press = () => fireEvent.click(screen.getByRole('button', { name: 'Run simulation' }))
const type = (label: RegExp, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } })

async function runDefault() {
  render(<App />)
  press()
  await screen.findByRole('group', { name: 'Replay' })
}

const before = () => screen.getByRole('group', { name: /^Before \(no upgrades\)/ })
const after = () => screen.getByRole('group', { name: /^After \(selected upgrades\)/ })

describe('App', () => {
  it('posts the rainfall and budget inputs to /api/simulate', async () => {
    render(<App />)
    type(/Rain depth/, '90')
    type(/Runoff coefficient/, '')
    press()
    await screen.findByRole('group', { name: 'Replay' })

    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/simulate')
    expect(JSON.parse(init.body)).toEqual({
      area_id: 'synthetic_corridor_01',
      rainfall: { rain_depth_mm: 90, duration_hours: 1, source_class: 'USER_ASSUMPTION' },
      budget_inr: 3000000,
    })
  })

  it('blocks invalid input before calling the backend', () => {
    render(<App />)
    type(/Rain depth/, '900')
    type(/Duration/, '0')
    type(/Budget/, 'abc')
    press()

    expect(screen.getByText('Must be at most 500.')).toBeTruthy()
    expect(screen.getByText('Must be more than 0.')).toBeTruthy()
    expect(screen.getByText('Enter a number.')).toBeTruthy()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('shows loading, then the backend field errors', async () => {
    let answer!: (r: Response) => void
    fetchMock.mockImplementation(() => new Promise((resolve) => (answer = resolve)))
    render(<App />)
    press()
    expect(screen.getByRole('status').textContent).toContain('Running')

    answer(reply({ message: 'The request is not valid.', field_errors: { budget_inr: 'Bad budget' } }, 422))

    expect((await screen.findByRole('alert')).textContent).toContain('not valid')
    expect(screen.getByText('Bad budget')).toBeTruthy()
  })

  it('reports an unreachable backend and labels the fallback example', async () => {
    fetchMock.mockRejectedValue(new TypeError('failed to fetch'))
    render(<App />)
    press()
    expect((await screen.findByRole('alert')).textContent).toContain('Cannot reach')
    expect(screen.queryByRole('group', { name: 'Replay' })).toBeNull()

    fireEvent.click(screen.getByRole('button', { name: 'Show saved example instead' }))

    expect(screen.getByTestId('scenario').textContent).toContain('not your scenario')
  })

  it('rejects a response in the wrong format', async () => {
    fetchMock.mockImplementation(async () => reply({ status: 'COMPLETED' }))
    render(<App />)
    press()
    expect((await screen.findByRole('alert')).textContent).toContain('does not match')
  })

  it('replays t0 to t3 and lists the impacts', async () => {
    await runDefault()
    expect(within(before()).getByRole('button', { name: 'School: normal' })).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /^t3/ }))

    expect(within(before()).getByRole('button', { name: 'School: lost' })).toBeTruthy()
    expect(within(after()).getByRole('button', { name: 'School: normal' })).toBeTruthy()
    const impacts = screen.getByRole('region', { name: 'Impacts: Before' })
    expect(impacts.textContent).toContain('School: lost (unreachable)')
  })

  it('warns when inputs no longer match the results', async () => {
    await runDefault()
    type(/Rain depth/, '90')
    expect(screen.getByText(/Inputs have changed/)).toBeTruthy()
  })

  it('shows provenance for a selected asset', async () => {
    await runDefault()
    fireEvent.click(within(before()).getByRole('button', { name: /^Drain 1/ }))

    const detail = screen.getByRole('region', { name: 'Asset detail' })
    expect(within(detail).getByText('Synthetic')).toBeTruthy()
    expect(within(detail).getAllByText('Assumption').length).toBeGreaterThan(0)
  })
})
