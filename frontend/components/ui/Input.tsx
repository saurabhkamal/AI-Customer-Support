import { cn } from '@/lib/utils'
import { forwardRef } from 'react'

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  className?: string
}

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { label, error, className, id, ...props },
  ref,
) {
  const inputId = id || label?.toLowerCase().replace(/\s+/g, '-')

  return (
    <div className="w-full">
      {label && (
        <label
          htmlFor={inputId}
          className="block text-sm font-medium text-text-primary mb-1.5"
        >
          {label}
        </label>
      )}
      <input
        ref={ref}
        id={inputId}
        className={cn(
          'h-11 w-full rounded-lg border border-input-border px-3 text-sm text-text-primary placeholder:text-text-muted',
          'focus:outline-none focus:border-brand focus:ring-1 focus:ring-brand/20 transition-colors duration-150',
          'disabled:opacity-60 disabled:cursor-not-allowed bg-white',
          error && 'border-error focus:border-error focus:ring-error/20',
          className,
        )}
        {...props}
      />
      {error && (
        <p className="mt-1.5 text-xs text-error">{error}</p>
      )}
    </div>
  )
})
