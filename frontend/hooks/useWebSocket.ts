'use client'

import { useState, useEffect, useRef, useCallback } from 'react'
import type { Message } from '@/types'

interface UseWebSocketOptions {
  url: string | null
  enabled?: boolean
}

interface WebSocketMessage {
  type: string
  data: Message
}

const MAX_RETRIES = 3
const BASE_DELAY_MS = 1000

export function useWebSocket({ url, enabled = true }: UseWebSocketOptions) {
  const [messages, setMessages] = useState<Message[]>([])
  const [connected, setConnected] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const retriesRef = useRef(0)
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const enabledRef = useRef(enabled)
  const urlRef = useRef(url)

  useEffect(() => {
    enabledRef.current = enabled
    urlRef.current = url
  }, [enabled, url])

  const connect = useCallback(() => {
    if (!urlRef.current || !enabledRef.current) return

    try {
      const ws = new WebSocket(urlRef.current)
      wsRef.current = ws

      ws.onopen = () => {
        setConnected(true)
        setError(null)
        retriesRef.current = 0
      }

      ws.onmessage = (event) => {
        try {
          const parsed: WebSocketMessage = JSON.parse(event.data)
          if (parsed.type === 'message' && parsed.data) {
            setMessages((prev) => [...prev, parsed.data])
          }
        } catch {
          // ignore malformed messages
        }
      }

      ws.onerror = () => {
        setError('WebSocket connection error')
      }

      ws.onclose = () => {
        setConnected(false)
        wsRef.current = null

        if (enabledRef.current && retriesRef.current < MAX_RETRIES) {
          const delay = BASE_DELAY_MS * Math.pow(2, retriesRef.current)
          retriesRef.current += 1
          timeoutRef.current = setTimeout(() => {
            connect()
          }, delay)
        } else if (retriesRef.current >= MAX_RETRIES) {
          setError('Unable to connect after multiple attempts')
        }
      }
    } catch (err) {
      setError('Failed to create WebSocket connection')
    }
  }, [])

  useEffect(() => {
    if (!url || !enabled) return

    connect()

    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current)
      }
      if (wsRef.current) {
        wsRef.current.close()
        wsRef.current = null
      }
    }
  }, [url, enabled, connect])

  const sendMessage = useCallback((msg: string) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(msg)
    } else {
      setError('Not connected')
    }
  }, [])

  const clearMessages = useCallback(() => {
    setMessages([])
  }, [])

  return { messages, connected, error, sendMessage, clearMessages }
}
