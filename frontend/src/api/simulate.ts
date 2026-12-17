import type { Scene } from '../scene/useScene'
import type { Area, Catalogue, CopilotReply, SensitivityResponse, SimulateRequest, SimulateResponse, CityCatalogue, CityRequest, CityResult, SpreadRequest, SpreadResult } from '../types'

// Only for UI development without a backend. The real workflow never uses saved data.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

// Empty when the site and API share a host (local dev uses the Vite proxy). Set at build time otherwise.
const API_BASE = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '')

async function savedExample(): Promise<SimulateResponse> {
  const file = await import('../../../contracts/simulate-mock-response.json')
  return file.default as unknown as SimulateResponse
}

async function mockCatalogue(): Promise<Catalogue> {
  const example = await savedExample()
  return {
    areas: [{
      area_id: example.request.area_id,
      label: 'Saved example',
      description: 'UI development data. Nothing is simulated.',
      dataset_version: example.dataset_version,
      provenance: 'SYNTHETIC_ASSET',
      default_rain_depth_mm: example.request.rainfall.rain_depth_mm,
      default_budget_inr: example.request.budget_inr,
      upgrades: example.intervention.options,
    }],
    presets: [],
    defaults: {
      thresholds: {
        road_overflow_m3: 30, heat_stress_c: 35, heat_failure_c: 45,
        wind_gust_limit_kmh: 60, debris_capacity_reduction: 0.3,
      },
      repair_hours: { drain: 12, road: 4, power: 8 },
    },
  }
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
    Array.isArray(body.comparison) &&
    Array.isArray(body.strategies) &&
    Array.isArray(body.dependencies) &&
    body.accessibility?.baseline != null
  )
}

async function call(url: string, init?: RequestInit, timeout = TIMEOUT_MS): Promise<any> {
  let response: Response
  try {
    response = await fetch(API_BASE + url, { ...init, signal: AbortSignal.timeout(timeout) })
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

export async function getCatalogue(): Promise<Catalogue> {
  if (USE_MOCK) return mockCatalogue()
  const body = await call('/api/v1/areas')
  if (!Array.isArray(body?.areas) || body.areas.length === 0 || !body.defaults) {
    throw new SimulateError('The backend returned no datasets.')
  }
  return body
}

const post = (body: unknown): RequestInit => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export async function simulate(request: SimulateRequest): Promise<SimulateResponse> {
  if (USE_MOCK) return savedExample()
  const body = await call('/api/simulate', post(request))
  if (!looksComplete(body)) {
    throw new SimulateError('The backend response does not match the expected format.')
  }
  return body
}

export async function sensitivity(request: SimulateRequest): Promise<SensitivityResponse> {
  if (USE_MOCK) throw new SimulateError('Sensitivity needs the backend; it is not available in mock mode.')
  const body = await call('/api/sensitivity', post(request))
  if (!Array.isArray(body?.variations)) {
    throw new SimulateError('The backend response does not match the expected format.')
  }
  return body
}

// a model answer can take several tool rounds
const COPILOT_TIMEOUT_MS = 120_000

export async function copilotStatus(): Promise<{ available: boolean; message: string; token_required?: boolean }> {
  if (USE_MOCK) return { available: false, message: 'There is no backend in mock mode.' }
  const body = await call('/api/copilot/status')
  if (typeof body?.available !== 'boolean') throw new SimulateError('The copilot status is not readable.')
  return body
}

export async function askCopilot(question: string, scenario: SimulateRequest, token?: string): Promise<CopilotReply> {
  const request = post({ question, scenario })
  if (token) request.headers = { ...request.headers, 'X-Demo-Token': token }
  const body = await call('/api/copilot', request, COPILOT_TIMEOUT_MS)
  if (!Array.isArray(body?.tool_calls)) {
    throw new SimulateError('The backend response does not match the expected format.')
  }
  return body
}

export async function getCityCatchments(): Promise<CityCatalogue> {
  const body = await call('/api/v1/city/catchments')
  if (!Array.isArray(body?.catchments)) throw new SimulateError('The backend returned no catchments.')
  return body
}

export async function simulateCity(request: CityRequest): Promise<CityResult> {
  const body = await call('/api/v1/city/simulate', post(request))
  if (!body?.summary) throw new SimulateError('The backend returned an incomplete result.')
  return body
}

export async function getArea(areaId: string): Promise<Area> {
  const body = await call(`/api/v1/areas/${encodeURIComponent(areaId)}`)
  if (!body?.area_id || !Array.isArray(body.upgrades)) throw new SimulateError('The backend returned an incomplete area.')
  return body
}

export async function getScene(areaId: string): Promise<Scene> {
  const body = await call(`/api/v1/areas/${encodeURIComponent(areaId)}/scene`)
  if (!Array.isArray(body?.buildings)) throw new SimulateError('The backend returned an incomplete scene.')
  return body
}

export async function getSpread(areaId: string, request: SpreadRequest): Promise<SpreadResult> {
  const body = await call(`/api/v1/areas/${encodeURIComponent(areaId)}/spread`, post(request))
  if (!body?.summary) throw new SimulateError('The backend returned an incomplete result.')
  return body
}
