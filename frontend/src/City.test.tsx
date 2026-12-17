// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import City from './modules/City'

const catchment = { catchment_id: 'c001', name: '210 km of drains', drains: 946, roads: 4895, facilities: 1526, power_nodes: 80, tertiary_lines: 10, tertiary_km: 12.5, min_lat: 12.8, min_lon: 77.5, max_lat: 13, max_lon: 77.7 }
const result = {
  run_id: 'city_abc', dataset_version: 'bengaluru-city-test',
  summary: { overflowing_drains: 4, overflow_volume_m3: 10, runoff_volume_m3: 20, blocked_roads: 7, facilities_lost: 2, people_affected: 900 },
  affected: { drains: [], roads: [], facilities: [] },
  choke_points: [{ asset_id: 'pw_1', label: 'Substation', layer: 'power', score: 30, lat: 12.9, lon: 77.6 }],
  provenance_summary: { counts: { USER_ASSUMPTION: 62, REAL_SOURCE_GEOMETRY: 38 }, total_values: 100, user_assumption_share: 0.62 },
  assumptions: ['An assumption.'], limitations: ['A limitation.'],
}

const answer = (body: unknown, ok = true) => ({ ok, status: ok ? 200 : 500, json: async () => body })
afterEach(() => { cleanup(); vi.unstubAllGlobals() })

test('runs the chosen catchment and shows impact and the assumed share', async () => {
  const fetch = vi.fn(async (url: string, _init?: RequestInit) => answer(url.endsWith('/catchments') ? { dataset_version: 'v', catchments: [catchment] } : result))
  vi.stubGlobal('fetch', fetch)
  render(<City />)
  fireEvent.click(await screen.findByRole('button', { name: 'Run catchment' }))
  const impact = await screen.findByRole('list', { name: 'Impact' })
  expect(within(impact).getByText('900')).toBeTruthy()
  expect(screen.getByTestId('provenance-share').textContent).toContain('62%')
  expect(screen.getByRole('region', { name: 'Choke points' }).textContent).toContain('Substation')
  expect(JSON.parse(String(fetch.mock.calls[1][1]?.body))).toEqual({ catchment_id: 'c001', rain_depth_mm: 30 })
})

test('says so when the backend fails and offers to try again', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => answer({ message: 'The store is missing.' }, false)))
  render(<City />)
  expect((await screen.findByRole('alert')).textContent).toContain('The store is missing.')
  expect(screen.getByRole('button', { name: 'Try again' })).toBeTruthy()
})
