import type { MonitoringData, Risk } from './monitoring'

const configuredUrl = import.meta.env.VITE_API_BASE_URL?.trim()
const baseUrl = (configuredUrl || 'http://127.0.0.1:8000/api/v1').replace(/\/+$/, '')
export const defaultSource = configuredUrl ? 'api' : 'simulation'
export type DataSource = 'simulation' | 'api'

export interface NewMeasurement {
  observedAt: string
  rain: number
  water: number
  durationMinutes: number
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(baseUrl + path, options)
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new Error('SelRisk API sunucusuna erişilemedi.')
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}))
    if (typeof payload.detail === 'string') throw new Error(payload.detail)
    if (response.status === 422) throw new Error('Ölçüm tarihini, süreyi ve ölçüm değerlerini kontrol edin.')
    throw new Error('API isteği başarısız oldu (' + response.status + ').')
  }
  return response.json()
}

export function getApiData(signal: AbortSignal): Promise<MonitoringData> {
  return request('/overview', { signal })
}

export function saveMeasurement(stationId: string, measurement: NewMeasurement): Promise<{ assessment: { risk: Risk } }> {
  return request('/stations/' + encodeURIComponent(stationId) + '/measurements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(measurement),
  })
}
