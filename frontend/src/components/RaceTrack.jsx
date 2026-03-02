const statusColors = {
  pending: 'bg-gray-700',
  running: 'bg-forge-500',
  completed: 'bg-emerald-500',
  failed: 'bg-red-500',
  timeout: 'bg-amber-500',
}

export default function RaceTrack({ runs }) {
  const maxSteps = 10

  return (
    <div className="card">
      <h3 className="text-sm font-medium text-gray-400 mb-4 uppercase tracking-wide">
        Race Progress
      </h3>
      <div className="space-y-3">
        {runs.map((run) => {
          const progress = run.status === 'completed'
            ? 100
            : run.status === 'failed'
            ? (run.total_steps / maxSteps) * 100
            : (run.total_steps / maxSteps) * 100

          return (
            <div key={run.id} className="flex items-center gap-3">
              <div className="w-36 truncate text-sm text-gray-300">
                {run.model_name}
              </div>
              <div className="flex-1 bg-gray-800 rounded-full h-2.5 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    statusColors[run.status] || 'bg-gray-600'
                  } ${run.status === 'running' ? 'animate-pulse' : ''}`}
                  style={{ width: `${Math.min(progress, 100)}%` }}
                />
              </div>
              <div className="w-20 text-right">
                <span
                  className={`text-xs px-2 py-0.5 rounded-full ${
                    run.status === 'completed'
                      ? 'bg-emerald-500/10 text-emerald-400'
                      : run.status === 'running'
                      ? 'bg-forge-500/10 text-forge-400'
                      : run.status === 'failed'
                      ? 'bg-red-500/10 text-red-400'
                      : 'bg-gray-800 text-gray-500'
                  }`}
                >
                  {run.status}
                </span>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
