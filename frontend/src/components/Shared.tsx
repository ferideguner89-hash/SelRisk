import type { ReactNode } from 'react'
import { ChevronDown } from 'lucide-react'
import { risks, type Risk, type Station } from '../data/monitoring'

export function RiskBadge({ risk }: { risk: Risk }) {
  const { color, label } = risks[risk]
  return <span className="risk-badge" style={{ color }}><span className="status-dot" />{label}</span>
}

export function SelectField({ label, value, onChange, children }: {
  label: string; value: string; onChange: (value: string) => void; children: ReactNode
}) {
  return <label className="field">{label}<span className="relative">
    <select value={value} onChange={event => onChange(event.target.value)}>{children}</select>
    <ChevronDown size={16} className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2" aria-hidden />
  </span></label>
}

export function RegionSelect({ stations, value, onChange }: { stations: Station[]; value: string; onChange: (value: string) => void }) {
  const regions = [...new Set(stations.map(station => station.region))].sort((a, b) => a.localeCompare(b, 'tr'))
  return <SelectField label="Bölge" value={value} onChange={onChange}>
    <option value="">Tüm bölgeler</option>
    {regions.map(region => <option value={region} key={region}>{region}</option>)}
  </SelectField>
}

export function DateField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return <label className="field">{label}<input type="date" value={value} onChange={event => onChange(event.target.value)} /></label>
}

export function DataTable({ headers, children }: { headers: string[]; children: ReactNode }) {
  return <div className="overflow-x-auto" tabIndex={0} role="region" aria-label={headers.join(', ')}>
    <table><thead><tr>{headers.map(header => <th key={header} scope="col">{header}</th>)}</tr></thead><tbody>{children}</tbody></table>
  </div>
}
