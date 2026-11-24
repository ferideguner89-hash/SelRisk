import { useState, type FormEvent } from 'react'
import { saveMeasurement } from '../data/api'
import { risks, type Station } from '../data/monitoring'
import { Panel } from './Panel'
import { SelectField } from './Shared'

function istanbulNow() {
  const parts = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  })
  return parts.format(new Date()).replace(' ', 'T')
}

export function MeasurementForm({ stations, onSaved }: { stations: Station[]; onSaved: () => void }) {
  const [stationId, setStationId] = useState(stations[0]?.id ?? '')
  const [timestamp, setTimestamp] = useState(istanbulNow)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState<{ error: boolean; text: string }>()
  const selectedId = stations.some(station => station.id === stationId) ? stationId : stations[0]?.id ?? ''

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy || !selectedId) return
    const fields = new FormData(event.currentTarget)
    setBusy(true)
    setMessage(undefined)
    try {
      const result = await saveMeasurement(selectedId, {
        observedAt: timestamp + ':00+03:00',
        durationMinutes: Number(fields.get('duration')),
        rain: Number(fields.get('rain')),
        water: Number(fields.get('water')),
      })
      setMessage({ error: false, text: 'Ölçüm kaydedildi. Risk seviyesi ' + risks[result.assessment.risk].label + '.' })
      onSaved()
    } catch (error) {
      setMessage({ error: true, text: error instanceof Error ? error.message : 'Ölçüm kaydedilemedi.' })
    } finally {
      setBusy(false)
    }
  }

  return <Panel title="Yeni ölçüm" description="Ölçümler eğitim amaçlı değerlendirilir.">
    <form onSubmit={submit} className="space-y-3">
      <div className="filter-grid">
        <SelectField label="İstasyon" value={selectedId} onChange={setStationId}>
          {stations.map(station => <option key={station.id} value={station.id}>{station.name} · {station.region}</option>)}
        </SelectField>
        <label className="field">Ölçüm zamanı (TSİ)<input type="datetime-local" required value={timestamp} onChange={event => setTimestamp(event.target.value)} /></label>
        <label className="field">Süre (dakika)<input name="duration" type="number" min="1" max="1440" defaultValue="60" required /></label>
        <label className="field">Toplam yağış (mm)<input name="rain" type="number" min="0" max="10000" step="any" required /></label>
        <label className="field">Su seviyesi (m)<input name="water" type="number" min="0" max="1000" step="any" required /></label>
      </div>
      <button type="submit" className="button sm:w-auto" disabled={busy || !selectedId}>{busy ? 'Kaydediliyor…' : 'Ölçümü kaydet'}</button>
      {message && <p role={message.error ? 'alert' : 'status'} className={message.error ? 'text-rose-300' : 'text-emerald-300'}>{message.text}</p>}
    </form>
  </Panel>
}
