import type { Area, SimulateRequest, SimulateResponse } from '../types'

// Only for UI development without a backend. The real workflow never uses saved data.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

async function savedExample(): Promise<SimulateResponse> {
  const file = await import('../../../contracts/simulate-mock-response.json')
  return file.default as unknown as SimulateResponse
}

async function mockAreas(): Promise<Area[]> {
  const example = await savedExample()
  return [{
    area_id: example.request.area_id,
    label: 'Saved example',
    description: 'UI development data. Nothing is simulated.',
    dataset_version: example.dataset_version,
    provenance: 'SYNTHETIC_ASSET',
    default_rain_depth_mm: example.request.rainfall.rain_depth_mm,
    default_budget_inr: example.request.budget_inr,
    upgrades: example.intervention.options,
  }]
}

const TIMEOUT_MS = 30_000

export class SimulateError extends Error {
  constructor(message: string, readonly fieldErrors: Record<string, string> = {}) {
    super(message)
  }
}

const UNREACHABLE = 'Cannot reach the simulation backend. Check that it is running, then try again.'

function looksComplete(body: any): body is SimulateResponse {
  return (
    body?.status === 'COMPLETED' &&
    Array.isArray(body.network?.assets) &&
    body.baseline?.frames?.length === 4 &&
    body.after?.frames?.length === 4 &&
    Array.isArray(body.intervention?.options) &&
    Array.isArray(body.comparison)
  )
}

async function call(url: string, init?: RequestInit): Promise<any> {
  let response: Response
  try {
    response = await fetch(url, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'TimeoutError') {
      throw new SimulateError('The simulation backend took too long. Try again.')
    }
    throw new SimulateError(UNREACHABLE)
  }

  const body = await response.json().catch(() => null)
  if (!response.ok) {
    // no JSON error body means the dev proxy could not reach the backend
    throw new SimulateError(
      body?.message ?? `${UNREACHABLE} (HTTP ${response.status})`,
      body?.field_errors,
    )
  }
  return body
}

export async function getAreas(): Promise<Area[]> {
  if (USE_MOCK) return mockAreas()
  const body = await call('/api/v1/areas')
  if (!Array.isArray(body?.areas) || body.areas.length === 0) {
    throw new SimulateError('The backend returned no datasets.')
  }
  return body.areas
}

export async function simulate(request: SimulateRequest): Promise<SimulateResponse> {
  if (USE_MOCK) return savedExample()
  const body = await call('/api/simulate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  })
  if (!looksComplete(body)) {
    throw new SimulateError('The backend response does not match the expected format.')
  }
  return body
}
