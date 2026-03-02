import { useState, useEffect } from 'react'
import { LeaderboardBarChart, ModelRadarChart } from '../components/ScoreChart'

export default function Leaderboard() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [sortKey, setSortKey] = useState('avg_score')

  useEffect(() => {
    fetch('/api/leaderboard')
      .then((r) => r.json())
      .then((d) => {
        setData(d)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [])

  const sorted = [...data].sort((a, b) => (b[sortKey] || 0) - (a[sortKey] || 0))

  const columns = [
    { key: 'avg_score', label: 'Overall' },
    { key: 'avg_correctness', label: 'Correctness' },
    { key: 'avg_efficiency', label: 'Efficiency' },
    { key: 'avg_latency', label: 'Latency' },
    { key: 'avg_tool_accuracy', label: 'Tool Acc.' },
    { key: 'total_runs', label: 'Runs' },
  ]

  const providerBadge = {
    groq: 'bg-orange-500/10 text-orange-400',
    gemini: 'bg-blue-500/10 text-blue-400',
    huggingface: 'bg-yellow-500/10 text-yellow-400',
    ollama: 'bg-green-500/10 text-green-400',
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-20 text-center text-gray-500">
        Loading leaderboard...
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <h1 className="text-3xl font-bold text-gray-100 mb-2">Leaderboard</h1>
      <p className="text-gray-500 mb-8">
        Aggregated scores across all completed races
      </p>

      {data.length === 0 ? (
        <div className="card text-center py-16 text-gray-500">
          No race data yet. Submit a task to get started!
        </div>
      ) : (
        <>
          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <div className="card">
              <h3 className="text-sm font-medium text-gray-400 mb-4 uppercase tracking-wide">
                Overall Scores
              </h3>
              <LeaderboardBarChart data={sorted} />
            </div>
            <div className="card">
              <h3 className="text-sm font-medium text-gray-400 mb-4 uppercase tracking-wide">
                Model Comparison
              </h3>
              <ModelRadarChart data={sorted} />
            </div>
          </div>

          {/* Table */}
          <div className="card overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-800">
                  <th className="text-left py-3 px-3 text-gray-500 font-medium">
                    #
                  </th>
                  <th className="text-left py-3 px-3 text-gray-500 font-medium">
                    Model
                  </th>
                  {columns.map((col) => (
                    <th
                      key={col.key}
                      onClick={() => setSortKey(col.key)}
                      className={`text-right py-3 px-3 font-medium cursor-pointer transition-colors ${
                        sortKey === col.key
                          ? 'text-forge-400'
                          : 'text-gray-500 hover:text-gray-300'
                      }`}
                    >
                      {col.label}
                      {sortKey === col.key && ' ↓'}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {sorted.map((row, i) => (
                  <tr
                    key={row.model_id}
                    className="border-b border-gray-800/50 hover:bg-gray-800/30"
                  >
                    <td className="py-3 px-3 text-gray-600">{i + 1}</td>
                    <td className="py-3 px-3">
                      <div className="flex items-center gap-2">
                        <span className="text-gray-100 font-medium">
                          {row.model_name}
                        </span>
                        <span
                          className={`text-[10px] px-1.5 py-0.5 rounded-full ${
                            providerBadge[row.provider] || ''
                          }`}
                        >
                          {row.provider}
                        </span>
                      </div>
                    </td>
                    {columns.map((col) => (
                      <td
                        key={col.key}
                        className="py-3 px-3 text-right text-gray-300 tabular-nums"
                      >
                        {col.key === 'total_runs' || col.key === 'avg_tokens'
                          ? Math.round(row[col.key] || 0)
                          : ((row[col.key] || 0) * 100).toFixed(1) + '%'}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}
