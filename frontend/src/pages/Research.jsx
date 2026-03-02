import { useState, useEffect } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts'

const COLORS = [
  '#5c7cfa', '#51cf66', '#fcc419', '#ff6b6b',
  '#cc5de8', '#20c997', '#ff922b', '#339af0',
]

export default function Research() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetch('/api/research/analytics')
      .then((r) => r.json())
      .then((d) => {
        setAnalytics(d)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center text-gray-500">
        Loading analytics...
      </div>
    )
  }

  if (!analytics) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center text-gray-500">
        Failed to load analytics data.
      </div>
    )
  }

  const { summary, by_category } = analytics

  // Build chart data per category
  const categories = Object.keys(by_category)
  const allModels = [
    ...new Set(
      categories.flatMap((cat) =>
        by_category[cat].map((m) => m.model_name)
      )
    ),
  ]

  const categoryChartData = categories.map((cat) => {
    const entry = { category: cat }
    by_category[cat].forEach((m) => {
      entry[m.model_name] = m.avg_score
    })
    return entry
  })

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <h1 className="text-3xl font-bold text-gray-100 mb-2">
        Research Dashboard
      </h1>
      <p className="text-gray-500 mb-8">
        Empirical benchmarking data on open-source LLMs for agentic task
        completion
      </p>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-10">
        <div className="card text-center">
          <p className="text-3xl font-bold text-forge-400">
            {summary.total_tasks}
          </p>
          <p className="text-sm text-gray-500 mt-1">Total Tasks</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-emerald-400">
            {summary.total_completed_runs}
          </p>
          <p className="text-sm text-gray-500 mt-1">Completed Runs</p>
        </div>
        <div className="card text-center">
          <p className="text-3xl font-bold text-amber-400">
            {summary.active_models}
          </p>
          <p className="text-sm text-gray-500 mt-1">Active Models</p>
        </div>
      </div>

      {/* Category Performance Chart */}
      {categories.length > 0 && (
        <div className="card mb-8">
          <h3 className="text-sm font-medium text-gray-400 mb-4 uppercase tracking-wide">
            Performance by Category
          </h3>
          <ResponsiveContainer width="100%" height={350}>
            <BarChart data={categoryChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="category" stroke="#6b7280" tick={{ fontSize: 12 }} />
              <YAxis domain={[0, 1]} stroke="#6b7280" tick={{ fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#111827',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              {allModels.map((model, i) => (
                <Bar
                  key={model}
                  dataKey={model}
                  fill={COLORS[i % COLORS.length]}
                  radius={[4, 4, 0, 0]}
                />
              ))}
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Category Details */}
      {categories.map((cat) => (
        <div key={cat} className="card mb-4">
          <h3 className="text-sm font-semibold text-gray-300 mb-3 capitalize">
            {cat}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {by_category[cat]
              .sort((a, b) => b.avg_score - a.avg_score)
              .map((model) => (
                <div
                  key={model.model_name}
                  className="bg-gray-800/50 rounded-lg px-3 py-2.5"
                >
                  <p className="text-sm font-medium text-gray-200 truncate">
                    {model.model_name}
                  </p>
                  <div className="flex items-baseline gap-2 mt-1">
                    <span className="text-lg font-bold text-forge-400">
                      {(model.avg_score * 100).toFixed(1)}%
                    </span>
                    <span className="text-xs text-gray-500">
                      ({model.runs} runs)
                    </span>
                  </div>
                </div>
              ))}
          </div>
        </div>
      ))}

      {categories.length === 0 && (
        <div className="card text-center py-16 text-gray-500">
          No analytics data yet. Run some races to generate data!
        </div>
      )}
    </div>
  )
}
