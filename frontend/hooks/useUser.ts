'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from './useAuth'
import type { UserRole } from '@/types'

const ROLE_HOME: Record<UserRole, string> = {
  admin: '/admin/dashboard',
  agent: '/agent/dashboard',
  customer: '/chat',
}

export function useUser(requiredRole?: UserRole) {
  const router = useRouter()
  const { user, loading, error, logout } = useAuth()

  useEffect(() => {
    if (loading) return

    if (!user) {
      router.replace('/login')
      return
    }

    if (requiredRole && user.role !== requiredRole) {
      router.replace(ROLE_HOME[user.role])
    }
  }, [user, loading, requiredRole, router])

  return { user, loading, error, logout }
}
