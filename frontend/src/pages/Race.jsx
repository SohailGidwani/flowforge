import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import useSocket from '../hooks/useSocket'
import ModelCard from '../components/ModelCard'
import RaceTrack from '../components/RaceTrack'

export default function Race() {
  const { taskId } = useParams()
  const { steps, connected, completedRuns } = useSocket(taskId)
  const [task, setTask] = useState(null)
  const [polling, setPolling] = useState(true)

  // Poll for task data
  useEffect(() => {
    if (!taskId) return
    const fetchTask = () => {
      fetch(`/api/tasks/${taskId}`)
        .then((r) => r.json())
        .then((data) => {
          setTask(data)
          if (data.status === 'completed' || data.status === 'failed') {
            setPolling(false)
          }
        })
        .catch(() => {})
    }
    fetchTask()
    if (!polling) return
    const interval = setInterval(fetchTask, 3000)
    return () => clearInterval(interval)
  }, [taskId, polling])

  // Group steps by run_id
  const stepsByRun = steps.reduce((acc, step) => {
    const rid = step.run_id
    if (!acc[rid]) acc[rid] = []
    acc[rid].push(step)
    return acc
  }, {})

  const runs = task?.runs || []
  const allDone = runs.length > 0 && runs.every((r) => r.status === 'completed' || r.status === 'failed')

  // Find winner
  const winner = allDone
    ? runs
        .filter((r) => r.status === 'completed' && r.score)
        .sort((a, b) => (b.score?.overall_score || 0) - (a.score?.overall_score || 0))[0]
    : null

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <Link to="/" className="text-sm text-gray-500 hover:text-gray-300 mb-1 inline-block">
            &larr; Back to Arena
          </Link>
          <h1 className="text-2xl font-bold text-gray-100">Race</h1>
          {task && (
            <p className="text-gray-400 text-sm mt-1 max-w-2xl truncate">
              {task.prompt}
            </p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <span
            className={`w-2 h-2 rounded-full ${
              connected ? 'bg-emerald-500' : 'bg-red-500'
            }`}
          />
          <span className="text-xs text-gray-500">
            {connected ? 'Live' : 'Disconnected'}
          </span>
        </div>
      </div>

      {/* Winner Banner */}
      {winner && (
        <div className="card bg-gradient-to-r from-amber-500/10 to-yellow-500/10 border-amber-500/30 mb-6">
          <div className="flex items-center gap-3">
            <span className="text-2xl">&#127942;</span>
            <div>
              <p className="font-semibold text-amber-400">
                {winner.model_name} wins!
              </p>
              <p className="text-sm text-gray-400">
                Score: {(winner.score?.overall_score * 100).toFixed(1)}% |{' '}
                {winner.total_steps} steps |{' '}
                {winner.total_tokens_in + winner.total_tokens_out} tokens
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Race Progress */}
      {runs.length > 0 && <RaceTrack runs={runs} />}

      {/* Model Cards Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mt-6">
        {runs.map((run) => (
          <ModelCard
            key={run.id}
            run={run}
            liveSteps={stepsByRun[run.id] || []}
            isWinner={winner?.id === run.id}
          />
        ))}
      </div>

      {/* Loading state */}
      {!task && (
        <div className="text-center py-20 text-gray-500">
          <svg
            className="animate-spin h-8 w-8 mx-auto mb-3 text-forge-600"
            viewBox="0 0 24 24"
          >
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          Loading race...
        </div>
      )}
    </div>
  )
}
