import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { formatNumber, type Measurement } from '../data/monitoring'

export function MeasurementChart({ measurements, metric }: { measurements: Measurement[]; metric: 'rain' | 'water' }) {
  const dates = new Map<string, number[]>()
  for (const item of measurements) {
    const values = dates.get(item.date) ?? []
    values.push(item[metric])
    dates.set(item.date, values)
  }
  const points = [...dates].sort(([a], [b]) => a.localeCompare(b)).map(([date, values]) => ({
    date: date.slice(8) + '.' + date.slice(5, 7),
    value: values.reduce((sum, value) => sum + value, 0) / values.length,
  }))
  const color = metric === 'rain' ? '#60a5fa' : '#2dd4bf'
  const unit = metric === 'rain' ? 'mm' : 'm'

  if (!points.length) return <p className="empty">Bu aralıkta ölçüm bulunamadı.</p>

  return <div className="chart-frame">
    <ResponsiveContainer width="100%" height="100%" minWidth={0}>
      <AreaChart data={points} margin={{ top: 12, right: 12, left: 0, bottom: 0 }}>
        <defs><linearGradient id={'fill-' + metric} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity={0.37} /><stop offset="100%" stopColor={color} stopOpacity={0.02} />
        </linearGradient></defs>
        <CartesianGrid vertical={false} stroke="#26354c" strokeDasharray="4 4" />
        <XAxis dataKey="date" tickLine={false} axisLine={false} tick={{ fill: '#a0afc4', fontSize: 12 }} minTickGap={18} />
        <YAxis width={52} unit={' ' + unit} tickLine={false} axisLine={false} tick={{ fill: '#a0afc4', fontSize: 12 }} />
        <Tooltip contentStyle={{ background: '#14233b', border: '1px solid #334766', borderRadius: 10 }}
          formatter={value => [typeof value === 'number' ? formatNumber(value) + ' ' + unit : '', 'Ortalama']} />
        <Area type="monotone" dataKey="value" stroke={color} strokeWidth={2.5} fill={'url(#fill-' + metric + ')'} dot={points.length === 1} />
      </AreaChart>
    </ResponsiveContainer>
  </div>
}
