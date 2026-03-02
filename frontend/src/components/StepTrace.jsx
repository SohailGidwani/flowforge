import { useState } from 'react'

const typeStyles = {
  tool_call: {
    bg: 'bg-blue-500/5 border-blue-500/20',
    label: 'Tool Call',
    labelColor: 'text-blue-400',
  },
  answer: {
    bg: 'bg-emerald-500/5 border-emerald-500/20',
    label: 'Answer',
    labelColor: 'text-emerald-400',
  },
  think: {
    bg: 'bg-gray-800/50 border-gray-700',
    label: 'Thinking',
    labelColor: 'text-gray-400',
  },
}

export default function StepTrace({ step }) {
  const [showDetails, setShowDetails] = useState(false)
  const style = typeStyles[step.step_type] || typeStyles.think

  return (
    <div className={`border rounded-lg px-3 py-2 ${style.bg}`}>
      <div
        className="flex items-center justify-between cursor-pointer"
        onClick={() => setShowDetails(!showDetails)}
      >
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono text-gray-600">
            #{step.step_number}
          </span>
          <span className={`text-xs font-medium ${style.labelColor}`}>
            {style.label}
          </span>
          {step.tool_name && (
            <code className="text-xs bg-gray-800 px-1.5 py-0.5 rounded text-gray-300">
              {step.tool_name}
            </code>
          )}
        </div>
        {step.latency_ms && (
          <span className="text-[10px] text-gray-600">
            {(step.latency_ms / 1000).toFixed(1)}s
          </span>
        )}
      </div>

      {/* Thought content */}
      {step.content && (
        <p className="text-xs text-gray-400 mt-1.5 leading-relaxed">
          {step.content.length > 200 && !showDetails
            ? step.content.slice(0, 200) + '...'
            : step.content}
        </p>
      )}

      {/* Expanded details */}
      {showDetails && (
        <div className="mt-2 space-y-2">
          {step.tool_input && (
            <div>
              <p className="text-[10px] text-gray-600 uppercase mb-0.5">
                Input
              </p>
              <pre className="text-xs text-gray-300 bg-gray-900 rounded px-2 py-1.5 overflow-x-auto whitespace-pre-wrap">
                {step.tool_input}
              </pre>
            </div>
          )}
          {step.tool_output && (
            <div>
              <p className="text-[10px] text-gray-600 uppercase mb-0.5">
                Output
              </p>
              <pre className="text-xs text-gray-300 bg-gray-900 rounded px-2 py-1.5 overflow-x-auto whitespace-pre-wrap max-h-40 overflow-y-auto">
                {step.tool_output}
              </pre>
            </div>
          )}
          {step.answer && (
            <div>
              <p className="text-[10px] text-gray-600 uppercase mb-0.5">
                Answer
              </p>
              <p className="text-sm text-gray-200">{step.answer}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
