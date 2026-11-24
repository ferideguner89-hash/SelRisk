import { useState } from 'react'
import { Panel } from '../components/Panel'
import { RiskMap } from '../components/RiskMap'
import { RiskBadge, SelectField } from '../components/Shared'
import { risks, type MonitoringData } from '../data/monitoring'

export function MapPage({ stations, measurements }: MonitoringData) {
  const [level, setLevel] = useState('')
  const visible = stations.filter(station => !level || station.risk === level)

  return <div className="space-y-5">
    <div className="map-page">
      <Panel title="Rize izleme bölgeleri" description="Bölge ayrıntılarını görmek için harita işaretçisini seçin." action={
        <SelectField label="Risk seviyesi" value={level} onChange={setLevel}>
          <option value="">Tüm seviyeler</option>
          {Object.entries(risks).map(([value, risk]) => <option key={value} value={value}>{risk.label}</option>)}
        </SelectField>
      }>
        <RiskMap stations={visible} measurements={measurements} />
      </Panel>
    </div>
    <Panel title="Haritadaki bölgeler">
      <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {visible.map(station => <li className="region-card" key={station.id}>
          <div><strong>{station.region}</strong><p className="muted text-sm">{station.name}</p></div><RiskBadge risk={station.risk} />
        </li>)}
      </ul>
      {visible.length === 0 && <p className="empty">Gösterilecek bölge bulunamadı.</p>}
    </Panel>
  </div>
}
