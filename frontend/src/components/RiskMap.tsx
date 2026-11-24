import { divIcon, latLngBounds } from 'leaflet'
import { MapContainer, Marker, Popup, TileLayer, ZoomControl, useMap } from 'react-leaflet'
import { useEffect } from 'react'
import { RiskBadge } from './Shared'
import { formatNumber, risks, type MonitoringData, type Station } from '../data/monitoring'

function FitStations({ stations }: { stations: Station[] }) {
  const map = useMap()
  useEffect(() => {
    if (stations.length) map.fitBounds(latLngBounds(stations.map(station => station.position)), { padding: [35, 35], maxZoom: 12, animate: false })
  }, [map, stations])
  return null
}

export function RiskMap({ stations, measurements }: Pick<MonitoringData, 'stations' | 'measurements'>) {
  return <>
    <div className="map-frame" role="region" aria-label="Örnek bölgelerin risk haritası">
      <MapContainer center={[41.09, 40.7]} zoom={10} scrollWheelZoom={false} zoomControl={false} zoomAnimation={false}>
        <TileLayer url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıcıları' />
        <ZoomControl position="topright" />
        <FitStations stations={stations} />
        {stations.map(station => {
          const latest = measurements.findLast(measurement => measurement.stationId === station.id)
          const icon = divIcon({
            className: 'station-marker',
            html: '<span style="--marker-color:' + risks[station.risk].color + '"></span>',
            iconSize: [24, 24],
            iconAnchor: [12, 12],
          })
          return <Marker key={station.id} position={station.position} icon={icon} title={station.region} alt={station.region}>
            <Popup><strong>{station.region} · {station.name}</strong><br /><RiskBadge risk={station.risk} />
              {latest && <div>Yağış {formatNumber(latest.rain)} mm · Su {formatNumber(latest.water)} m</div>}
            </Popup>
          </Marker>
        })}
      </MapContainer>
    </div>
    <div className="flex flex-wrap items-center gap-3 pt-4 text-sm">
      <span className="muted">Risk seviyesi</span>
      <RiskBadge risk="low" /><RiskBadge risk="medium" /><RiskBadge risk="high" />
      {stations.some(station => station.risk === 'unknown') && <RiskBadge risk="unknown" />}
      {stations.length === 0 && <span className="muted">Bu filtreye uygun bölge bulunamadı.</span>}
    </div>
  </>
}
