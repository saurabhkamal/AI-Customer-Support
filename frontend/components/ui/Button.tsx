import { Spinner } from './Spinner'
import { cn } from '@/lib/utils'

interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'tertiary' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
  disabled?: boolean
  children: React.ReactNode
  onClick?: () => void
  type?: 'button' | 'submit'
  className?: string
  suppressHydrationWarning?: boolean
}

const variantStyles = {
  primary: 'bg-brand text-white hover:bg-brand-hover',
  secondary: 'border border-border bg-white text-text-primary hover:bg-bg',
  tertiary: 'text-brand hover:underline bg-transparent',
  danger: 'bg-error text-white hover:opacity-90',
}

const sizeStyles = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-sm',
  lg: 'px-6 py-2.5 text-base',
}

export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  disabled = false,
  children,
  onClick,
  type = 'button',
  className,
  suppressHydrationWarning,
}: ButtonProps) {
  const isDisabled = disabled || loading

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={isDisabled}
      suppressHydrationWarning
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-full font-medium transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-brand/30 focus:ring-offset-1',
        variantStyles[variant],
        sizeStyles[size],
        isDisabled && 'opacity-60 cursor-not-allowed pointer-events-none',
        className,
      )}
    >
      {loading && <Spinner size="sm" className={variant === 'secondary' ? 'text-text-muted' : 'text-white'} />}
      {children}
    </button>
  )
}
