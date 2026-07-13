import { Line, LineChart, ResponsiveContainer, Tooltip } from 'recharts'

// Deliberately minimal — no axes, no gridlines, no legend. Apple, not Excel:
// the sparkline is there to back up the sentence above it, not to be
// studied on its own (Constitution, "Explain before visualizing").
export default function TrendSparkline({ data, color = '#4f46e5' }) {
  if (!data || data.length < 2) return null

  return (
    <div className="h-12 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 4, right: 4, bottom: 4, left: 4 }}>
          <Tooltip
            contentStyle={{ fontSize: 11, borderRadius: 8, border: '1px solid #e2e8f0' }}
            labelFormatter={(label) => label}
            formatter={(value) => [value, 'value']}
          />
          <Line type="monotone" dataKey="value" stroke={color} strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
