'use client'

import { useState, useRef, useEffect } from 'react'
import { AppShell } from '@/components/layout/AppShell'
import { useUser } from '@/hooks/useUser'
import { MessageSquare, Send, Bot } from 'lucide-react'
import { cn } from '@/lib/utils'

interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
}

export default function AdminChatPage() {
  const { user, loading, logout } = useUser('admin')
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [responding, setResponding] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  if (loading || !user) return null

  const handleSend = () => {
    const text = input.trim()
    if (!text || responding) return

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: new Date(),
    }
    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setResponding(true)

    setTimeout(() => {
      const aiMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content:
          "Thank you for your message. I'm looking into this for you. This is a demo response - the backend will power real AI responses via RAG and OpenAI.",
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, aiMsg])
      setResponding(false)
    }, 1200)
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const formatTime = (d: Date) =>
    d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

  return (
    <AppShell user={user} onLogout={logout}>
      <div className="flex flex-col h-full max-h-[calc(100vh-64px)]">
        {/* Header */}
        <div className="bg-white border-b border-border px-6 py-4 flex-shrink-0">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-full bg-brand/10 flex items-center justify-center">
              <Bot className="h-5 w-5 text-brand" />
            </div>
            <div>
              <h1 className="text-base font-semibold text-text-primary">AI Assistant</h1>
              <p className="text-xs text-text-muted">Powered by Neo Bank Knowledge Base</p>
            </div>
            <span className="ml-auto flex items-center gap-1.5 text-xs text-success font-medium">
              <span className="h-1.5 w-1.5 rounded-full bg-success inline-block" />
              Online
            </span>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-6 py-6 space-y-4 bg-bg">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center py-16">
              <div className="h-14 w-14 rounded-full bg-brand/10 flex items-center justify-center mb-4">
                <MessageSquare className="h-7 w-7 text-brand" />
              </div>
              <p className="text-base font-medium text-text-primary">AI Customer Support</p>
              <p className="text-sm text-text-muted mt-1 max-w-xs">
                Send a message to get help from our AI Assistant.
              </p>
            </div>
          )}

          {messages.map((msg) => (
            <div
              key={msg.id}
              className={cn(
                'flex gap-3',
                msg.role === 'user' ? 'justify-end' : 'justify-start',
              )}
            >
              {msg.role === 'assistant' && (
                <div className="h-8 w-8 rounded-full bg-brand/10 flex items-center justify-center flex-shrink-0 mt-1">
                  <Bot className="h-4 w-4 text-brand" />
                </div>
              )}
              <div
                className={cn(
                  'max-w-sm rounded-2xl px-4 py-2.5 text-sm',
                  msg.role === 'user'
                    ? 'bg-brand text-white rounded-tr-sm'
                    : 'bg-white border border-border text-text-primary rounded-tl-sm',
                )}
              >
                <p className="leading-relaxed">{msg.content}</p>
                <p
                  className={cn(
                    'text-[11px] mt-1',
                    msg.role === 'user' ? 'text-white/70 text-right' : 'text-text-muted',
                  )}
                >
                  {formatTime(msg.timestamp)}
                </p>
              </div>
            </div>
          ))}

          {responding && (
            <div className="flex gap-3 justify-start">
              <div className="h-8 w-8 rounded-full bg-brand/10 flex items-center justify-center flex-shrink-0">
                <Bot className="h-4 w-4 text-brand" />
              </div>
              <div className="bg-white border border-border rounded-2xl rounded-tl-sm px-4 py-3">
                <div className="flex gap-1 items-center">
                  <span className="h-1.5 w-1.5 rounded-full bg-text-muted animate-bounce [animation-delay:0ms]" />
                  <span className="h-1.5 w-1.5 rounded-full bg-text-muted animate-bounce [animation-delay:150ms]" />
                  <span className="h-1.5 w-1.5 rounded-full bg-text-muted animate-bounce [animation-delay:300ms]" />
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="bg-white border-t border-border px-6 py-4 flex-shrink-0">
          <div className="flex gap-3 items-end">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Type a message... (Enter to send)"
              rows={1}
              suppressHydrationWarning
              className="flex-1 resize-none rounded-lg border border-input-border px-3 py-2.5 text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 transition-colors duration-150 min-h-[44px] max-h-28"
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || responding}
              suppressHydrationWarning
              className="h-11 w-11 rounded-full bg-brand text-white flex items-center justify-center hover:bg-brand-hover transition-colors duration-150 disabled:opacity-50 disabled:cursor-not-allowed flex-shrink-0"
            >
              <Send className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    </AppShell>
  )
}
