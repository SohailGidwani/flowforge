import { useState } from 'react'
import StepTrace from './StepTrace'

const providerIcons = {
  groq: 'G',
  gemini: 'Ge',
  huggingface: 'HF',
  ollama: 'OL',
}

export default function ModelCard({ run, liveSteps, isWinner }) {
  const [expanded, setExpanded] = useState(true)

  // Merge persisted steps with live steps (prefer persisted if available)
  const persistedSteps = run.steps || []
  const displaySteps = persistedSteps.length > 0 ? persistedSteps : liveSteps

  return (
    <div
      className={`card transition-all ${
        isWinner ? 'ring-1 ring-amber-500/50 border-amber-500/30' : ''
      }`}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2.5">
          <div
            className={`w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold ${
              run.status === 'completed'
                ? 'bg-emerald-500/20 text-emerald-400'
                : run.status === 'running'
                ? 'bg-forge-500/20 text-forge-400'
                : run.status === 'failed'
                ? 'bg-red-500/20 text-red-400'
                : 'bg-gray-800 text-gray-500'
            }`}
          >
            {providerIcons[run.provider] || '?'}
          </div>
          <div>
            <h3 className="font-medium text-gray-100 text-sm">
              {run.model_name}
              {isWinner && <span className="ml-1.5 text-amber-400">&#127942;</span>}
            </h3>
            <p className="text-xs text-gray-500">{run.provider}</p>
          </div>
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-gray-500 hover:text-gray-300 text-xs"
        >
          {expanded ? 'Collapse' : 'Expand'}
        </button>
      </div>

      {/* Stats */}
      <div className="flex gap-4 text-xs text-gray-500 mb-3">
        <span>Steps: {run.total_steps || displaySteps.length}</span>
        <span>
          Tokens: {(run.total_tokens_in || 0) + (run.total_tokens_out || 0)}
        </span>
        {run.score && (
          <span className="text-forge-400">
            Score: {(run.score.overall_score * 100).toFixed(1)}%
          </span>
        )}
      </div>

      {/* Error */}
      {run.error_message && (
        <div className="text-xs text-red-400 bg-red-500/10 rounded px-2.5 py-1.5 mb-3">
          {run.error_message}
        </div>
      )}

      {/* Final Answer */}
      {run.final_answer && (
        <div className="bg-emerald-500/5 border border-emerald-500/20 rounded-lg px-3 py-2.5 mb-3">
          <p className="text-xs font-medium text-emerald-400 mb-1">
            Final Answer
          </p>
          <p className="text-sm text-gray-200">{run.final_answer}</p>
        </div>
      )}

      {/* Steps */}
      {expanded && displaySteps.length > 0 && (
        <div className="space-y-2 mt-3 max-h-80 overflow-y-auto">
          {displaySteps.map((step, i) => (
            <StepTrace key={i} step={step} />
          ))}
          {run.status === 'running' && (
            <div className="flex items-center gap-2 text-xs text-forge-400 py-2">
              <svg className="animate-spin h-3 w-3" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Thinking...
            </div>
          )}
        </div>
      )}
    </div>
  )
}
