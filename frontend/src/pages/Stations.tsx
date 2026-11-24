import { Panel } from '../components/Panel'
import { MeasurementForm } from '../components/MeasurementForm'
import { DataTable, RiskBadge } from '../components/Shared'
import { formatDate, formatNumber, type MonitoringData } from '../data/monitoring'

export function Stations({ stations, measurements, onSaved }: MonitoringData & { onSaved?: () => void }) {
  return <div className="space-y-5">
    {onSaved && stations.length > 0 && <MeasurementForm stations={stations} onSaved={onSaved} />}
    <Panel title="İstasyon envanteri" description={stations.filter(station => station.connected).length + ' / ' + stations.length + ' istasyon çevrimiçi'}>
    {stations.length ? <DataTable headers={['İstasyon', 'Konum', 'Son ölçüm', 'Yağış (mm)', 'Su seviyesi (m)', 'Bağlantı', 'Risk']}>
      {stations.map(station => {
        const latest = measurements.findLast(item => item.stationId === station.id)
        return <tr key={station.id}>
          <td><strong>{station.name}</strong><p className="muted text-sm">{station.id}</p></td>
          <td>{station.region}<p className="muted text-sm">{formatNumber(station.position[0])}° K · {formatNumber(station.position[1])}° D</p></td>
          <td>{latest ? formatDate(latest.date) + ' · ' + latest.time : '—'}</td>
          <td>{latest ? formatNumber(latest.rain) : '—'}</td><td>{latest ? formatNumber(latest.water) : '—'}</td>
          <td><span className={station.connected ? 'text-emerald-300' : 'text-slate-300'}>{station.connected ? 'Çevrimiçi' : 'Çevrimdışı'}</span></td>
          <td><RiskBadge risk={station.risk} /></td>
        </tr>
      })}
    </DataTable> : <p className="empty">Henüz izleme istasyonu yok.</p>}
    </Panel>
  </div>
}
