'use client'

import { useState, useEffect, FormEvent } from 'react'
import { useUser } from '@/hooks/useUser'
import { adminService } from '@/services/admin'
import { AppShell } from '@/components/layout/AppShell'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Textarea } from '@/components/ui/Textarea'
import { Button } from '@/components/ui/Button'
import { Spinner } from '@/components/ui/Spinner'
import { Eye, EyeOff } from 'lucide-react'
import type { AIConfig } from '@/types'

export default function AdminSettingsPage() {
  const { user, loading: userLoading, logout } = useUser('admin')
  const [config, setConfig] = useState<AIConfig | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)

  // Form state
  const [model, setModel] = useState('')
  const [temperature, setTemperature] = useState(0.7)
  const [maxTokens, setMaxTokens] = useState(1024)
  const [systemPrompt, setSystemPrompt] = useState('')
  const [ragTopK, setRagTopK] = useState(5)

  // API keys
  const [apiKeys, setApiKeys] = useState<Array<{ id: string; name: string; key_preview: string }>>([])
  const [showKeys, setShowKeys] = useState<Record<string, boolean>>({})

  useEffect(() => {
    if (!user) return
    Promise.all([
      adminService.getAIConfig(),
      adminService.getApiKeys().catch(() => []),
    ])
      .then(([cfg, keys]) => {
        setConfig(cfg)
        setModel(cfg.model)
        setTemperature(cfg.temperature)
        setMaxTokens(cfg.max_tokens)
        setSystemPrompt(cfg.system_prompt)
        setRagTopK(cfg.rag_top_k)
        setApiKeys(Array.isArray(keys) ? keys : [])
      })
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : 'Failed to load settings'
        setError(message)
      })
      .finally(() => setLoading(false))
  }, [user])

  const handleSave = async (e: FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError(null)
    setSuccess(false)
    try {
      await adminService.updateAIConfig({
        model,
        temperature,
        max_tokens: maxTokens,
        system_prompt: systemPrompt,
        rag_top_k: ragTopK,
      })
      setSuccess(true)
      setTimeout(() => setSuccess(false), 3000)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Failed to save settings'
      setError(message)
    } finally {
      setSaving(false)
    }
  }

  if (userLoading) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    )
  }

  if (!user) return null

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="p-6 max-w-2xl">
        <div className="mb-6">
          <h1 className="text-xl font-semibold text-text-primary">Settings</h1>
          <p className="text-sm text-text-muted mt-0.5">Configure AI and system settings</p>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-16">
            <Spinner size="lg" />
          </div>
        )}

        {!loading && (
          <>
            <Card className="mb-6">
              <h2 className="text-base font-semibold text-text-primary mb-5">AI Configuration</h2>
              <form onSubmit={handleSave} className="space-y-5">
                <Input
                  label="Model"
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  placeholder="gpt-4o"
                />

                <div>
                  <label className="block text-sm font-medium text-text-primary mb-1.5">
                    Temperature: <span className="text-brand font-semibold">{temperature}</span>
                  </label>
                  <input
                    type="range"
                    min={0}
                    max={2}
                    step={0.1}
                    value={temperature}
                    onChange={(e) => setTemperature(parseFloat(e.target.value))}
                    className="w-full accent-brand"
                  />
                  <div className="flex justify-between text-xs text-text-muted mt-1">
                    <span>0 (Deterministic)</span>
                    <span>2 (Creative)</span>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-text-primary mb-1.5">Max Tokens</label>
                    <input
                      type="number"
                      min={256}
                      max={8192}
                      value={maxTokens}
                      onChange={(e) => setMaxTokens(parseInt(e.target.value, 10))}
                      className="h-11 w-full rounded-lg border border-input-border px-3 text-sm text-text-primary focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 transition-colors duration-150 bg-white"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-text-primary mb-1.5">RAG Top K</label>
                    <input
                      type="number"
                      min={1}
                      max={20}
                      value={ragTopK}
                      onChange={(e) => setRagTopK(parseInt(e.target.value, 10))}
                      className="h-11 w-full rounded-lg border border-input-border px-3 text-sm text-text-primary focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 transition-colors duration-150 bg-white"
                    />
                  </div>
                </div>

                <Textarea
                  label="System Prompt"
                  value={systemPrompt}
                  onChange={(e) => setSystemPrompt(e.target.value)}
                  placeholder="You are a helpful customer support assistant..."
                  className="min-h-[160px]"
                />

                {error && (
                  <div className="rounded-lg bg-error/10 border border-error/20 px-3 py-2.5">
                    <p className="text-sm text-error">{error}</p>
                  </div>
                )}

                {success && (
                  <div className="rounded-lg bg-success/10 border border-success/20 px-3 py-2.5">
                    <p className="text-sm text-success">Settings saved successfully.</p>
                  </div>
                )}

                <div className="flex justify-end">
                  <Button type="submit" variant="primary" loading={saving}>
                    Save Settings
                  </Button>
                </div>
              </form>
            </Card>

            <Card>
              <h2 className="text-base font-semibold text-text-primary mb-4">API Keys</h2>
              <p className="text-sm text-text-muted mb-4">
                API keys are managed server-side. Contact your administrator to create or revoke keys.
              </p>
              {apiKeys.length === 0 ? (
                <p className="text-sm text-text-muted">No API keys configured.</p>
              ) : (
                <div className="space-y-2">
                  {apiKeys.map((key) => (
                    <div
                      key={key.id}
                      className="flex items-center justify-between gap-3 bg-bg border border-border rounded-lg px-3 py-2.5"
                    >
                      <div>
                        <p className="text-sm font-medium text-text-primary">{key.name}</p>
                        <p className="text-xs font-mono text-text-muted mt-0.5">
                          {showKeys[key.id] ? key.key_preview : '••••••••••••••••'}
                        </p>
                      </div>
                      <button
                        onClick={() => setShowKeys((prev) => ({ ...prev, [key.id]: !prev[key.id] }))}
                        className="text-text-muted hover:text-text-primary transition-colors duration-150 p-1"
                      >
                        {showKeys[key.id] ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </>
        )}
      </div>
    </AppShell>
  )
}
