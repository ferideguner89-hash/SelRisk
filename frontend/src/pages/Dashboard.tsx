import { BellRing, CloudRain, Droplets, MapPin } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Panel } from '../components/Panel'
import { RiskBadge } from '../components/Shared'
import { RiskMap } from '../components/RiskMap'
import { MeasurementChart } from '../components/MeasurementChart'
import { formatDate, formatNumber, type MonitoringData } from '../data/monitoring'

export function Dashboard({ stations, measurements, warnings, summary }: MonitoringData) {
  const recentDates = [...new Set(measurements.map(item => item.date))].sort().slice(-7)
  const latestDate = recentDates.at(-1)
  const recent = measurements.filter(item => item.date === latestDate)
  const maxRain = summary?.maxRain ?? (recent.length ? Math.max(...recent.map(item => item.rain)) : null)
  const maxWater = summary?.maxWater ?? (recent.length ? Math.max(...recent.map(item => item.water)) : null)
  const stats = [
    { label: 'En yüksek yağış', value: maxRain === null ? '—' : formatNumber(maxRain), unit: 'mm', note: 'Son ölçüm günü', icon: CloudRain, color: 'blue' },
    { label: 'En yüksek su seviyesi', value: maxWater === null ? '—' : formatNumber(maxWater), unit: 'm', note: 'Son ölçüm günü', icon: Droplets, color: 'teal' },
    { label: 'Aktif uyarılar', value: summary?.activeAlerts ?? warnings.filter(item => item.active).length, unit: '', note: 'Etkin eğitim uyarıları', icon: BellRing, color: 'amber' },
    { label: 'İzlenen bölgeler', value: summary?.monitoredRegions ?? new Set(stations.map(item => item.region)).size, unit: '', note: 'İzleme ağı', icon: MapPin, color: 'violet' },
  ]

  return <div className="space-y-5">
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 2xl:grid-cols-4 xl:grid-cols-4">
      {stats.map(({ label, value, unit, note, icon: Icon, color }) => <article className="panel stat" key={label}>
        <div className={'stat-icon ' + color}><Icon size={22} aria-hidden /></div>
        <h2 className="muted mt-4 text-sm">{label}</h2>
        <p className="stat-value">{value} <span>{unit}</span></p>
        <p className="muted mt-1 text-sm">{note}</p>
      </article>)}
    </div>
    <div className="dashboard-grid">
      <Panel title="Bölgesel risk haritası" description="Rize ve çevresindeki örnek izleme bölgeleri" action={<Link className="text-link" to="/risk-haritasi">Haritayı aç</Link>}>
        <RiskMap stations={stations} measurements={measurements} />
      </Panel>
      <Panel title="Yağış eğilimi" description="Son 7 ölçüm günü · Günlük istasyon ortalaması" action={<Link className="text-link" to="/veri-analizi">Veri analizi</Link>}>
        <MeasurementChart measurements={measurements.filter(item => recentDates.includes(item.date))} metric="rain" />
      </Panel>
    </div>
    <Panel title="Son uyarılar" action={<Link className="text-link" to="/erken-uyarilar">Tüm uyarılar</Link>}>
      {!warnings.length && <p className="empty">Henüz uyarı kaydı yok.</p>}
      {warnings.slice(0, 3).map(item => <div className="warning-row" key={item.id}>
        <span className="warning-icon"><BellRing size={18} aria-hidden /></span>
        <div><strong>{item.title}</strong><p className="muted text-sm">{stations.find(station => station.id === item.stationId)?.region} · {formatDate(item.date)} · {item.time}</p></div>
        <RiskBadge risk={item.risk} />
      </div>)}
    </Panel>
  </div>
}
