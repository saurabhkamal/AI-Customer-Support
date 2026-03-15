'use client'

import { Header } from './Header'
import { Sidebar } from './Sidebar'
import type { User } from '@/types'

interface AppShellProps {
  user: User
  onLogout: () => void
  children: React.ReactNode
}

export function AppShell({ user, onLogout, children }: AppShellProps) {
  return (
    <div className="min-h-screen bg-bg flex flex-col">
      <Header user={user} onLogout={onLogout} />
      <div className="flex flex-1 min-h-0 overflow-hidden" style={{ height: 'calc(100vh - 56px)' }}>
        <Sidebar role={user.role} />
        <main className="flex-1 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  )
}
