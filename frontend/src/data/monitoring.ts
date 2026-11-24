export type Risk = 'low' | 'medium' | 'high' | 'unknown'

export interface Station {
  id: string
  region: string
  name: string
  position: [number, number]
  risk: Risk
  connected: boolean
}

export interface Measurement {
  id?: string
  stationId: string
  date: string
  time: string
  rain: number
  water: number
}

export interface Warning {
  id: string
  stationId: string
  date: string
  time: string
  title: string
  risk: Risk
  active: boolean
}

export interface MonitoringData {
  stations: Station[]
  measurements: Measurement[]
  warnings: Warning[]
  summary?: {
    latestDate: string | null
    maxRain: number | null
    maxWater: number | null
    activeAlerts: number
    monitoredRegions: number
  }
}

export const risks: Record<Risk, { label: string; color: string }> = {
  low: { label: 'Düşük', color: '#34d399' },
  medium: { label: 'Orta', color: '#fbbf24' },
  high: { label: 'Yüksek', color: '#fb7185' },
  unknown: { label: 'Belirsiz', color: '#a3b2c9' },
}

export const formatNumber = (value: number) => value.toLocaleString('tr-TR', { maximumFractionDigits: 2 })
export const formatDate = (date: string) => new Date(date + 'T00:00:00').toLocaleDateString('tr-TR', { day: 'numeric', month: 'short', year: 'numeric' })
