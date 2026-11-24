import { useState } from 'react'
import { MeasurementChart } from '../components/MeasurementChart'
import { Panel } from '../components/Panel'
import { DataTable, DateField, RegionSelect } from '../components/Shared'
import { formatDate, formatNumber, type MonitoringData } from '../data/monitoring'

export function Analysis({ stations, measurements }: MonitoringData) {
  const [start, setStart] = useState('')
  const [end, setEnd] = useState('')
  const [region, setRegion] = useState('')
  const invalid = Boolean(start && end && start > end)
  const regionalStations = new Set(stations.filter(station => station.region === region).map(station => station.id))
  const filtered = invalid ? [] : measurements.filter(item =>
    (!start || item.date >= start) && (!end || item.date <= end) && (!region || regionalStations.has(item.stationId)),
  )
  const rows = [...filtered].sort((a, b) => (b.date + b.time).localeCompare(a.date + a.time))

  return <div className="space-y-5">
    <Panel title="Ölçüm filtreleri">
      <div className="filter-grid">
        <DateField label="Başlangıç tarihi" value={start} onChange={setStart} />
        <DateField label="Bitiş tarihi" value={end} onChange={setEnd} />
        <RegionSelect stations={stations} value={region} onChange={setRegion} />
        <button className="button" onClick={() => { setStart(''); setEnd(''); setRegion('') }}>Filtreleri temizle</button>
      </div>
      {invalid && <p role="alert" className="mt-3 text-rose-300">Başlangıç tarihi bitiş tarihinden önce veya aynı gün olmalıdır.</p>}
    </Panel>
    <div className="grid gap-5 lg:grid-cols-2">
      <Panel title="Yağış miktarı" description="Günlük ölçüm ortalaması (mm)"><MeasurementChart measurements={filtered} metric="rain" /></Panel>
      <Panel title="Su seviyesi" description="Günlük ölçüm ortalaması (m)"><MeasurementChart measurements={filtered} metric="water" /></Panel>
    </div>
    <Panel title="Geçmiş ölçümler" action={<span className="muted text-sm" role="status">{rows.length} kayıt</span>}>
      {rows.length ? <DataTable headers={['Tarih ve saat', 'İstasyon', 'Bölge', 'Yağış (mm)', 'Su seviyesi (m)']}>
        {rows.map(item => {
          const station = stations.find(entry => entry.id === item.stationId)
          return <tr key={item.id ?? item.stationId + item.date + item.time}>
            <td>{formatDate(item.date)} · {item.time}</td><td>{station?.name ?? item.stationId}</td><td>{station?.region ?? '—'}</td>
            <td>{formatNumber(item.rain)}</td><td>{formatNumber(item.water)}</td>
          </tr>
        })}
      </DataTable> : <p className="empty">Bu filtrelere uygun ölçüm bulunamadı.</p>}
    </Panel>
  </div>
}
