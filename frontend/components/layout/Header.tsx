'use client'

import { LogOut } from 'lucide-react'
import { Avatar } from '@/components/ui/Avatar'
import { APP_NAME } from '@/lib/constants'
import type { User } from '@/types'

interface HeaderProps {
  user: User
  onLogout: () => void
}

export function Header({ user, onLogout }: HeaderProps) {
  return (
    <header className="h-14 bg-white border-b border-border flex items-center justify-between px-6 flex-shrink-0">
      <div className="flex items-center gap-2">
        <span className="text-lg font-bold text-brand tracking-tight">{APP_NAME}</span>
      </div>
      <div className="flex items-center gap-3">
        <Avatar name={user.name} size="sm" />
        <span className="text-sm font-medium text-text-primary hidden sm:block">{user.name}</span>
        <button
          onClick={onLogout}
          className="flex items-center gap-1.5 text-sm text-text-muted hover:text-text-primary transition-colors duration-150 px-2 py-1.5 rounded-md hover:bg-bg"
          title="Sign out"
        >
          <LogOut className="h-4 w-4" />
          <span className="hidden sm:block">Sign out</span>
        </button>
      </div>
    </header>
  )
}
