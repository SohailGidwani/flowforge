import { useEffect, useRef, useState, useCallback } from 'react'
import { io } from 'socket.io-client'

const SOCKET_URL = import.meta.env.VITE_API_URL || ''

export default function useSocket(taskId) {
  const socketRef = useRef(null)
  const [steps, setSteps] = useState([])
  const [connected, setConnected] = useState(false)
  const [completedRuns, setCompletedRuns] = useState([])

  useEffect(() => {
    if (!taskId) return

    const socket = io(SOCKET_URL, {
      transports: ['websocket', 'polling'],
    })
    socketRef.current = socket

    socket.on('connect', () => {
      setConnected(true)
      socket.emit('join_race', { task_id: taskId })
    })

    socket.on('disconnect', () => setConnected(false))

    socket.on('step_update', (data) => {
      if (data.type === 'run_complete') {
        setCompletedRuns((prev) => [...prev, data])
      } else {
        setSteps((prev) => [...prev, data])
      }
    })

    return () => {
      socket.emit('leave_race', { task_id: taskId })
      socket.disconnect()
    }
  }, [taskId])

  const reset = useCallback(() => {
    setSteps([])
    setCompletedRuns([])
  }, [])

  return { steps, connected, completedRuns, reset }
}
