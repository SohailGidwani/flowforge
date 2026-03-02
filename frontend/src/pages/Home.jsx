import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import TaskForm from '../components/TaskForm'

export default function Home() {
  const navigate = useNavigate()
  const [challenges, setChallenges] = useState([])
  const [models, setModels] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch('/api/challenges')
      .then((r) => r.json())
      .then(setChallenges)
      .catch(() => {})

    fetch('/api/models')
      .then((r) => r.json())
      .then(setModels)
      .catch(() => {})
  }, [])

  const handleSubmit = async (data) => {
    setLoading(true)
    setError(null)
    try {
      const resp = await fetch('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })
      if (!resp.ok) {
        const err = await resp.json()
        throw new Error(err.error || 'Failed to submit task')
      }
      const result = await resp.json()
      navigate(`/race/${result.task_id}`)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const categoryColors = {
    math: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    research: 'bg-green-500/10 text-green-400 border-green-500/20',
    reasoning: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
    code: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    'multi-step': 'bg-rose-500/10 text-rose-400 border-rose-500/20',
  }

  const difficultyBadge = {
    easy: 'text-emerald-400',
    medium: 'text-amber-400',
    hard: 'text-red-400',
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      {/* Hero */}
      <div className="text-center mb-12">
        <h1 className="text-4xl sm:text-5xl font-bold mb-4">
          <span className="bg-gradient-to-r from-forge-400 to-forge-600 bg-clip-text text-transparent">
            Agent Model Arena
          </span>
        </h1>
        <p className="text-lg text-gray-400 max-w-2xl mx-auto">
          Which open-source model is actually best for agent tasks? Submit a task
          and watch models race to solve it in real time.
        </p>
      </div>

      {/* Task Form */}
      <div className="max-w-2xl mx-auto mb-14">
        <TaskForm
          models={models}
          onSubmit={handleSubmit}
          loading={loading}
        />
        {error && (
          <div className="mt-3 text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded-lg px-4 py-2.5">
            {error}
          </div>
        )}
      </div>

      {/* Challenges Grid */}
      {challenges.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold mb-5 text-gray-200">
            Curated Challenges
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {challenges.map((c) => (
              <button
                key={c.id}
                onClick={() => handleSubmit({ challenge_id: c.id })}
                disabled={loading}
                className="card text-left hover:border-forge-600/50 transition-colors group cursor-pointer disabled:opacity-50"
              >
                <div className="flex items-center gap-2 mb-2.5">
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full border ${
                      categoryColors[c.category] || 'bg-gray-800 text-gray-400'
                    }`}
                  >
                    {c.category}
                  </span>
                  {c.difficulty && (
                    <span
                      className={`text-xs font-medium ${
                        difficultyBadge[c.difficulty] || ''
                      }`}
                    >
                      {c.difficulty}
                    </span>
                  )}
                </div>
                <h3 className="font-medium text-gray-100 group-hover:text-forge-400 transition-colors mb-1.5">
                  {c.title}
                </h3>
                <p className="text-sm text-gray-500 line-clamp-2">
                  {c.prompt}
                </p>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
