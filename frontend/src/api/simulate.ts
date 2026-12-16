import mockResponse from '../../../contracts/simulate-mock-response.json'
import type { SimulateRequest, SimulateResponse } from '../types'

// Mock is the default until the backend exists. Set VITE_USE_MOCK=false to call it.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false'

export const MOCK = mockResponse as unknown as SimulateResponse

export async function simulate(request: SimulateRequest): Promise<SimulateResponse> {
  if (USE_MOCK) return MOCK

  const response = await fetch('/api/simulate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request),
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(body?.message ?? `Simulation failed (HTTP ${response.status})`)
  }
  return response.json()
}
