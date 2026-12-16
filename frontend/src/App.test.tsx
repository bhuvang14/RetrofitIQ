// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import example from '../../contracts/simulate-mock-response.json'
import App from './App'

const fetchMock = vi.fn()
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

const AREAS = {
  areas: [
    {
      area_id: 'synthetic_corridor_01', label: 'Demo corridor', description: 'Invented.',
      dataset_version: 'synthetic-corridor-0.1', provenance: 'SYNTHETIC_ASSET',
      default_rain_depth_mm: 60, default_budget_inr: 3000000,
      upgrades: example.intervention.options.map(({ selected: _s, reason: _r, ...option }) => option),
    },
    {
      area_id: 'engine_fixture_base', label: 'Test network', description: 'Fixture.',
      dataset_version: 'engine-network-fixture', provenance: 'SYNTHETIC_ASSET',
      default_rain_depth_mm: 25, default_budget_inr: 0, upgrades: [],
    },
  ],
}

let onSimulate: () => Promise<Response>
const posted = () => fetchMock.mock.calls.filter(([url]) => url === '/api/simulate')

beforeEach(() => {
  onSimulate = async () => reply(example)
  fetchMock.mockReset().mockImplementation(async (url: string) =>
    url === '/api/v1/areas' ? reply(AREAS) : onSimulate())
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const press = () => fireEvent.click(screen.getByRole('button', { name: 'Run simulation' }))
const type = (label: RegExp, value: string) =>
  fireEvent.change(screen.getByLabelText(label), { target: { value } })

async function open() {
  render(<App />)
  await screen.findByRole('button', { name: 'Run simulation' })
}

async function runDefault() {
  await open()
  press()
  await screen.findByRole('group', { name: 'Replay' })
}

const before = () => screen.getByRole('group', { name: /^Before \(no upgrades\)/ })
const after = () => screen.getByRole('group', { name: /^After \(selected upgrades\)/ })

describe('App', () => {
  it('posts the rainfall and budget inputs to /api/simulate', async () => {
    await open()
    type(/Rain depth/, '90')
    press()
    await screen.findByRole('group', { name: 'Replay' })

    expect(JSON.parse(posted()[0][1].body)).toEqual({
      area_id: 'synthetic_corridor_01',
      rainfall: { rain_depth_mm: 90, duration_hours: 1, source_class: 'USER_ASSUMPTION' },
      budget_inr: 3000000,
    })
  })

  it('posts the chosen dataset', async () => {
    await open()
    fireEvent.change(screen.getByLabelText(/Corridor/), { target: { value: 'engine_fixture_base' } })
    expect(screen.getByText('This dataset has no upgrade options.')).toBeTruthy()
    press()
    await screen.findByRole('group', { name: 'Replay' })

    expect(JSON.parse(posted()[0][1].body).area_id).toBe('engine_fixture_base')
  })

  it('posts chosen upgrades and blocks a choice over budget', async () => {
    await open()
    type(/Budget/, '3000000')
    fireEvent.click(screen.getByLabelText('Choose myself'))
    fireEvent.click(screen.getByLabelText(/undersized head drain/))
    fireEvent.click(screen.getByLabelText(/Sona junction/))
    press()
    expect(screen.getByRole('alert').textContent).toContain('more than the budget')
    expect(posted()).toHaveLength(0)

    fireEvent.click(screen.getByLabelText(/undersized head drain/))
    press()
    await screen.findByRole('group', { name: 'Replay' })
    expect(JSON.parse(posted()[0][1].body).upgrade_ids).toEqual(['UPG-002'])
  })

  it('blocks invalid input before calling the backend', async () => {
    await open()
    type(/Rain depth/, '900')
    type(/Duration/, '0')
    type(/Budget/, 'abc')
    press()

    expect(screen.getByText('Must be at most 500.')).toBeTruthy()
    expect(screen.getByText('Must be more than 0.')).toBeTruthy()
    expect(screen.getByText('Enter a number.')).toBeTruthy()
    expect(posted()).toHaveLength(0)
  })

  it('shows loading, then the backend field errors', async () => {
    let answer!: (r: Response) => void
    onSimulate = () => new Promise((resolve) => (answer = resolve))
    await open()
    press()
    expect(screen.getByRole('status').textContent).toContain('Running')

    answer(reply({ message: 'The request is not valid.', field_errors: { budget_inr: 'Bad budget' } }, 422))

    expect((await screen.findByRole('alert')).textContent).toContain('not valid')
    expect(screen.getByText('Bad budget')).toBeTruthy()
  })

  it('never substitutes saved results when the backend fails', async () => {
    onSimulate = () => Promise.reject(new TypeError('failed to fetch'))
    await open()
    press()
    expect((await screen.findByRole('alert')).textContent).toContain('Cannot reach')
    expect(screen.queryByRole('group', { name: 'Replay' })).toBeNull()
    expect(screen.queryByRole('button', { name: /example/i })).toBeNull()
  })

  it('offers a retry when datasets cannot be loaded', async () => {
    fetchMock.mockImplementationOnce(() => Promise.reject(new TypeError('down')))
    render(<App />)
    fireEvent.click(await screen.findByRole('button', { name: 'Retry' }))
    expect(await screen.findByRole('button', { name: 'Run simulation' })).toBeTruthy()
  })

  it('rejects a response in the wrong format', async () => {
    onSimulate = async () => reply({ status: 'COMPLETED' })
    await open()
    press()
    expect((await screen.findByRole('alert')).textContent).toContain('does not match')
  })

  it('replays t0 to t3 and lists the impacts', async () => {
    await runDefault()
    expect(within(before()).getByRole('button', { name: 'Clinic: normal' })).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /^t3/ }))

    expect(within(before()).getByRole('button', { name: 'Clinic: lost' })).toBeTruthy()
    expect(within(after()).getByRole('button', { name: 'Clinic: normal' })).toBeTruthy()
    const impacts = screen.getByRole('region', { name: 'Impacts: Before' })
    expect(impacts.textContent).toContain('Clinic: lost (unreachable)')
  })

  it('warns when inputs no longer match the results', async () => {
    await runDefault()
    type(/Rain depth/, '90')
    expect(screen.getByText(/Inputs have changed/)).toBeTruthy()
  })

  it('shows provenance for a selected asset', async () => {
    await runDefault()
    fireEvent.click(within(before()).getByRole('button', { name: /^Head drain/ }))

    const detail = screen.getByRole('region', { name: 'Asset detail' })
    expect(within(detail).getByText('Synthetic')).toBeTruthy()
    expect(within(detail).getAllByText('Assumption').length).toBeGreaterThan(0)
  })
})
