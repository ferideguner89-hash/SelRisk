import type { MonitoringData, Station } from './monitoring'

const stations: Station[] = [
  { id: 'SR-01', region: 'Ardeşen', name: 'Fırtına Deresi', position: [41.18, 41.02], risk: 'high', connected: true },
  { id: 'SR-02', region: 'Pazar', name: 'Hemşin Deresi', position: [41.17, 40.88], risk: 'medium', connected: true },
  { id: 'SR-03', region: 'Çayeli', name: 'Büyükdere', position: [41.08, 40.73], risk: 'medium', connected: true },
  { id: 'SR-04', region: 'Rize Merkez', name: 'Taşlıdere', position: [41.02, 40.58], risk: 'low', connected: true },
  { id: 'SR-05', region: 'İyidere', name: 'İyidere Çayı', position: [41.01, 40.36], risk: 'unknown', connected: false },
]

const history = [9, 16, 11, 22, 18, 34, 41, 27, 21, 14, 25, 37, 33, 42]

const dataset: MonitoringData = {
  stations,
  measurements: history.flatMap((rain, day) => stations.flatMap((station, index) => {
    if (!station.connected && day === history.length - 1) return []
    return [{
      stationId: station.id,
      date: '2026-11-' + String(day + 9).padStart(2, '0'),
      time: '09:30',
      rain: Math.max(0, rain - index * 4 + (day * index) % 6),
      water: Math.round((0.85 + rain * 0.037 - index * 0.16) * 100) / 100,
    }]
  })),
  warnings: [
    { id: 'U-01', stationId: 'SR-01', date: '2026-11-22', time: '09:30', title: 'Fırtına Deresi su seviyesi artışı', risk: 'high', active: true },
    { id: 'U-02', stationId: 'SR-02', date: '2026-11-22', time: '09:15', title: 'Pazar çevresinde yoğun yağış senaryosu', risk: 'medium', active: true },
    { id: 'U-03', stationId: 'SR-03', date: '2026-11-21', time: '16:45', title: 'Büyükdere havzasında yağış artışı', risk: 'medium', active: true },
    { id: 'U-04', stationId: 'SR-04', date: '2026-11-20', time: '11:20', title: 'Taşlıdere için izleme bildirimi', risk: 'low', active: false },
  ],
}

export async function getMonitoringData(): Promise<MonitoringData> {
  return dataset
}
