'use client'

import { useState } from 'react'
import { ChevronDown, ChevronUp, FileText } from 'lucide-react'
import { cn, formatRelativeTime } from '@/lib/utils'
import type { Message } from '@/types'

interface MessageBubbleProps {
  message: Message
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const [citationsOpen, setCitationsOpen] = useState(false)
  const isUser = message.role === 'user'
  const hasCitations = message.citations && message.citations.length > 0

  return (
    <div className={cn('flex gap-3', isUser ? 'flex-row-reverse' : 'flex-row')}>
      <div className="flex-shrink-0 mt-0.5">
        <div
          className={cn(
            'h-7 w-7 rounded-full flex items-center justify-center text-xs font-semibold',
            isUser ? 'bg-brand text-white' : 'bg-bg border border-border text-text-muted',
          )}
        >
          {isUser ? 'U' : message.role === 'agent' ? 'A' : 'AI'}
        </div>
      </div>
      <div className={cn('flex flex-col gap-1 max-w-[75%]', isUser ? 'items-end' : 'items-start')}>
        <div
          className={cn(
            'rounded-2xl px-4 py-2.5 text-sm leading-relaxed',
            isUser
              ? 'bg-brand text-white rounded-tr-sm'
              : 'bg-white border border-border text-text-primary rounded-tl-sm',
          )}
        >
          <p className="whitespace-pre-wrap break-words">{message.content}</p>
        </div>

        {hasCitations && (
          <div className="w-full">
            <button
              onClick={() => setCitationsOpen(!citationsOpen)}
              className="flex items-center gap-1 text-xs text-text-muted hover:text-brand transition-colors duration-150"
            >
              <FileText className="h-3 w-3" />
              {message.citations!.length} source{message.citations!.length !== 1 ? 's' : ''}
              {citationsOpen ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
            </button>

            {citationsOpen && (
              <div className="mt-1.5 space-y-1.5">
                {message.citations!.map((citation, index) => (
                  <div
                    key={`${citation.document_id}-${index}`}
                    className="bg-white border border-border rounded-lg px-3 py-2"
                  >
                    <p className="text-xs font-medium text-text-primary mb-0.5">{citation.title}</p>
                    <p className="text-xs text-text-muted line-clamp-2">{citation.chunk}</p>
                    <p className="text-xs text-text-muted mt-0.5">
                      Score: {(citation.score * 100).toFixed(0)}%
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        <span className="text-xs text-text-muted">{formatRelativeTime(message.created_at)}</span>
      </div>
    </div>
  )
}
