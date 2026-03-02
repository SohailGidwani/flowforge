import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  Legend,
} from 'recharts'

const COLORS = [
  '#5c7cfa',
  '#51cf66',
  '#fcc419',
  '#ff6b6b',
  '#cc5de8',
  '#20c997',
  '#ff922b',
  '#339af0',
]

export function LeaderboardBarChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} layout="vertical" margin={{ left: 20 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
        <XAxis type="number" domain={[0, 1]} stroke="#6b7280" tick={{ fontSize: 12 }} />
        <YAxis dataKey="model_name" type="category" stroke="#6b7280" tick={{ fontSize: 11 }} width={120} />
        <Tooltip
          contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
          labelStyle={{ color: '#e5e7eb' }}
        />
        <Bar dataKey="avg_score" fill="#5c7cfa" radius={[0, 4, 4, 0]} name="Avg Score" />
      </BarChart>
    </ResponsiveContainer>
  )
}

export function ModelRadarChart({ data }) {
  const metrics = ['avg_correctness', 'avg_efficiency', 'avg_latency', 'avg_tool_accuracy']
  const metricLabels = {
    avg_correctness: 'Correctness',
    avg_efficiency: 'Efficiency',
    avg_latency: 'Latency',
    avg_tool_accuracy: 'Tool Accuracy',
  }

  const radarData = metrics.map((m) => {
    const entry = { metric: metricLabels[m] }
    data.forEach((model) => {
      entry[model.model_name] = model[m]
    })
    return entry
  })

  return (
    <ResponsiveContainer width="100%" height={350}>
      <RadarChart data={radarData}>
        <PolarGrid stroke="#1f2937" />
        <PolarAngleAxis dataKey="metric" stroke="#6b7280" tick={{ fontSize: 11 }} />
        <PolarRadiusAxis domain={[0, 1]} stroke="#374151" tick={{ fontSize: 10 }} />
        {data.slice(0, 6).map((model, i) => (
          <Radar
            key={model.model_name}
            name={model.model_name}
            dataKey={model.model_name}
            stroke={COLORS[i % COLORS.length]}
            fill={COLORS[i % COLORS.length]}
            fillOpacity={0.1}
          />
        ))}
        <Legend wrapperStyle={{ fontSize: 11, color: '#9ca3af' }} />
        <Tooltip
          contentStyle={{ backgroundColor: '#111827', border: '1px solid #374151', borderRadius: '8px' }}
        />
      </RadarChart>
    </ResponsiveContainer>
  )
}
