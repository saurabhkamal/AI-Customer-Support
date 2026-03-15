'use client'

import { useState, useEffect, useCallback } from 'react'
import { authService } from '@/services/auth'
import type { User } from '@/types'

export function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const token = typeof window !== 'undefined'
      ? localStorage.getItem('euron_access_token')
      : null

    if (!token) {
      setLoading(false)
      return
    }

    authService.getMe()
      .then((u) => {
        setUser(u)
        setError(null)
      })
      .catch((err) => {
        setError(err?.message || 'Failed to load user')
        setUser(null)
        if (typeof window !== 'undefined') {
          localStorage.removeItem('euron_access_token')
          localStorage.removeItem('euron_refresh_token')
        }
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  const logout = useCallback(() => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('euron_access_token')
      localStorage.removeItem('euron_refresh_token')
      window.location.href = '/login'
    }
  }, [])

  return { user, loading, error, logout }
}
