'use client'

import { useState, FormEvent } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { authService } from '@/services/auth'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Select } from '@/components/ui/Select'
import { APP_NAME } from '@/lib/constants'

const ROLE_HOME = {
  admin: '/admin/dashboard',
  agent: '/agent/dashboard',
  customer: '/chat',
} as const

const roleOptions = [
  { value: 'customer', label: 'Customer' },
  { value: 'agent', label: 'Agent' },
  { value: 'admin', label: 'Admin' },
]

export default function LoginPage() {
  const router = useRouter()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('customer')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!email.trim()) {
      setError('Email is required')
      return
    }
    if (!password) {
      setError('Password is required')
      return
    }

    setLoading(true)
    try {
      const response = await authService.login(email.trim(), password)
      localStorage.setItem('euron_access_token', response.access_token)
      localStorage.setItem('euron_refresh_token', response.refresh_token)
      const home = ROLE_HOME[response.user.role as keyof typeof ROLE_HOME] || '/chat'
      router.push(home)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Login failed. Please check your credentials.'
      setError(message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-bg flex items-center justify-center p-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-brand tracking-tight">{APP_NAME}</h1>
          <p className="text-text-muted mt-2 text-sm">AI Customer Support Platform</p>
        </div>

        <div className="bg-white border border-border rounded-lg p-6">
          <h2 className="text-lg font-semibold text-text-primary mb-5">Sign in to your account</h2>

          <form onSubmit={handleSubmit} className="space-y-4" suppressHydrationWarning>
            <Input
              label="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              required
              suppressHydrationWarning
            />

            <Input
              label="Password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              autoComplete="current-password"
              required
              suppressHydrationWarning
            />

            <Select
              label="Role"
              value={role}
              onChange={(e) => setRole(e.target.value)}
              options={roleOptions}
              suppressHydrationWarning
            />

            {error && (
              <div className="rounded-lg bg-error/10 border border-error/20 px-3 py-2.5">
                <p className="text-sm text-error">{error}</p>
              </div>
            )}

            <Button
              type="submit"
              variant="primary"
              size="lg"
              loading={loading}
              className="w-full"
            >
              Sign in
            </Button>
          </form>

          <p className="mt-4 text-center text-sm text-text-muted">
            Don&apos;t have an account?{' '}
            <Link href="/signup" className="text-brand font-medium hover:underline transition-colors duration-150">
              Create one
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
