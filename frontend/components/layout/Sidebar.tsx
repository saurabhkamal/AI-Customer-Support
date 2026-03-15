'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import {
  LayoutDashboard,
  BookOpen,
  Users,
  BarChart2,
  Settings,
  Inbox,
  Ticket,
  MessageSquare,
  HelpCircle,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { UserRole } from '@/types'

interface NavItem {
  href: string
  label: string
  icon: React.ElementType
}

interface NavSection {
  title?: string
  items: NavItem[]
}

const adminSections: NavSection[] = [
  {
    items: [
      { href: '/admin/dashboard', label: 'Dashboard',     icon: LayoutDashboard },
      { href: '/admin/knowledge', label: 'Knowledge Base', icon: BookOpen },
      { href: '/admin/agents',    label: 'Agents',         icon: Users },
      { href: '/admin/analytics', label: 'Analytics',      icon: BarChart2 },
      { href: '/admin/settings',  label: 'Settings',       icon: Settings },
    ],
  },
  {
    title: 'Support',
    items: [
      { href: '/admin/support/chat',   label: 'Chat',        icon: MessageSquare },
      { href: '/admin/support/tickets', label: 'Tickets',    icon: Ticket },
      { href: '/admin/support/help',    label: 'Help Center', icon: HelpCircle },
    ],
  },
]

const agentSections: NavSection[] = [
  {
    items: [
      { href: '/agent/dashboard', label: 'Dashboard', icon: LayoutDashboard },
      { href: '/agent/inbox',     label: 'Inbox',     icon: Inbox },
      { href: '/agent/tickets',   label: 'Tickets',   icon: Ticket },
    ],
  },
]

const customerSections: NavSection[] = [
  {
    items: [
      { href: '/chat',    label: 'Chat',        icon: MessageSquare },
      { href: '/tickets', label: 'Tickets',     icon: Ticket },
      { href: '/help',    label: 'Help Center', icon: HelpCircle },
    ],
  },
]

const sectionsByRole: Record<UserRole, NavSection[]> = {
  admin:    adminSections,
  agent:    agentSections,
  customer: customerSections,
}

interface SidebarProps {
  role: UserRole
}

export function Sidebar({ role }: SidebarProps) {
  const pathname = usePathname()
  const sections = sectionsByRole[role] || []

  return (
    <aside className="w-56 bg-white border-r border-border flex flex-col flex-shrink-0 min-h-0">
      <nav className="flex-1 py-4 overflow-y-auto">
        {sections.map((section, sIdx) => (
          <div key={sIdx} className={sIdx > 0 ? 'mt-4' : ''}>
            {section.title && (
              <p className="px-6 mb-1 text-[11px] font-semibold uppercase tracking-wider text-text-muted">
                {section.title}
              </p>
            )}
            <ul className="space-y-0.5 px-3">
              {section.items.map((item) => {
                const Icon = item.icon
                const isActive = pathname === item.href || pathname.startsWith(item.href + '/')
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors duration-150',
                        isActive
                          ? 'bg-brand/10 text-brand'
                          : 'text-text-muted hover:text-text-primary hover:bg-bg',
                      )}
                    >
                      <Icon className="h-4 w-4 flex-shrink-0" />
                      {item.label}
                    </Link>
                  </li>
                )
              })}
            </ul>
          </div>
        ))}
      </nav>
    </aside>
  )
}
