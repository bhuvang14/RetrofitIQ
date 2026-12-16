import exampleResponse from '../../../contracts/simulate-mock-response.json'
import type { SimulateRequest, SimulateResponse } from '../types'

// The real backend is the default. VITE_USE_MOCK=true runs without one.
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

/** A saved backend response, only ever shown with a label saying so. */
export const EXAMPLE = exampleResponse as unknown as SimulateResponse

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

export async function simulate(request: SimulateRequest): Promise<SimulateResponse> {
  if (USE_MOCK) return EXAMPLE

  let response: Response
  try {
    response = await fetch('/api/simulate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'TimeoutError') {
      throw new SimulateError('The simulation took too long. Try again.')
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
  if (!looksComplete(body)) {
    throw new SimulateError('The backend response does not match the expected format.')
  }
  return body
}
