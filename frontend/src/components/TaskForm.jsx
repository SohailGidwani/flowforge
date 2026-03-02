import { useState } from 'react'

export default function TaskForm({ models, onSubmit, loading }) {
  const [prompt, setPrompt] = useState('')
  const [selectedModels, setSelectedModels] = useState([])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!prompt.trim()) return
    const data = { prompt: prompt.trim() }
    if (selectedModels.length > 0) {
      data.model_ids = selectedModels
    }
    onSubmit(data)
  }

  const toggleModel = (id) => {
    setSelectedModels((prev) =>
      prev.includes(id) ? prev.filter((m) => m !== id) : [...prev, id]
    )
  }

  const providerColors = {
    groq: 'border-orange-500/30 bg-orange-500/5 text-orange-400',
    gemini: 'border-blue-500/30 bg-blue-500/5 text-blue-400',
    huggingface: 'border-yellow-500/30 bg-yellow-500/5 text-yellow-400',
    ollama: 'border-green-500/30 bg-green-500/5 text-green-400',
  }

  return (
    <form onSubmit={handleSubmit} className="card">
      <label className="block mb-2 text-sm font-medium text-gray-300">
        Your Task
      </label>
      <textarea
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        placeholder="Ask anything — the models will use tools to find the answer..."
        rows={3}
        className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-3 text-gray-100
                   placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-forge-600
                   focus:border-transparent resize-none text-sm"
      />

      {/* Model Selection */}
      {models.length > 0 && (
        <div className="mt-4">
          <label className="block mb-2 text-xs font-medium text-gray-500 uppercase tracking-wide">
            Models {selectedModels.length > 0 && `(${selectedModels.length} selected)`}
          </label>
          <div className="flex flex-wrap gap-2">
            {models.map((m) => {
              const selected = selectedModels.includes(m.id)
              return (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => toggleModel(m.id)}
                  className={`text-xs px-3 py-1.5 rounded-full border transition-all ${
                    selected
                      ? 'bg-forge-600/20 border-forge-500 text-forge-400 ring-1 ring-forge-500/30'
                      : providerColors[m.provider] || 'border-gray-700 text-gray-400'
                  }`}
                >
                  {m.name}
                </button>
              )
            })}
          </div>
          <p className="text-xs text-gray-600 mt-1.5">
            Leave empty to race all models
          </p>
        </div>
      )}

      <button
        type="submit"
        disabled={!prompt.trim() || loading}
        className="btn-primary w-full mt-4"
      >
        {loading ? (
          <span className="flex items-center justify-center gap-2">
            <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Starting Race...
          </span>
        ) : (
          'Start Race'
        )}
      </button>
    </form>
  )
}
