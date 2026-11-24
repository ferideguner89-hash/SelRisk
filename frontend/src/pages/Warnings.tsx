import { useState } from 'react'
import { Panel } from '../components/Panel'
import { DataTable, DateField, RegionSelect, RiskBadge, SelectField } from '../components/Shared'
import { formatDate, risks, type MonitoringData } from '../data/monitoring'

export function Warnings({ stations, warnings }: MonitoringData) {
  const [level, setLevel] = useState('')
  const [region, setRegion] = useState('')
  const [date, setDate] = useState('')
  const regionalStations = new Set(stations.filter(station => station.region === region).map(station => station.id))
  const filtered = warnings.filter(item => (!level || item.risk === level) && (!region || regionalStations.has(item.stationId)) && (!date || item.date === date))

  return <div className="space-y-5">
    <Panel title="Uyarı filtreleri">
      <div className="filter-grid">
        <SelectField label="Risk seviyesi" value={level} onChange={setLevel}>
          <option value="">Tüm seviyeler</option>
          {Object.entries(risks).map(([value, risk]) => <option key={value} value={value}>{risk.label}</option>)}
        </SelectField>
        <RegionSelect stations={stations} value={region} onChange={setRegion} />
        <DateField label="Uyarı tarihi" value={date} onChange={setDate} />
        <button className="button" onClick={() => { setLevel(''); setRegion(''); setDate('') }}>Filtreleri temizle</button>
      </div>
    </Panel>
    <Panel title="Uyarı kayıtları" action={<span className="muted text-sm" role="status">{filtered.length} kayıt</span>}>
      {filtered.length ? <DataTable headers={['Uyarı', 'Bölge', 'Tarih ve saat', 'Risk seviyesi', 'Durum']}>
        {filtered.map(item => <tr key={item.id}>
          <td><strong>{item.title}</strong></td><td>{stations.find(station => station.id === item.stationId)?.region ?? '—'}</td>
          <td>{formatDate(item.date)} · {item.time}</td><td><RiskBadge risk={item.risk} /></td><td>{item.active ? 'Aktif' : 'Kapalı'}</td>
        </tr>)}
      </DataTable> : <p className="empty">Bu filtrelere uygun uyarı bulunamadı.</p>}
    </Panel>
  </div>
}
