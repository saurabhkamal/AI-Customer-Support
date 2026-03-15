import { cn } from '@/lib/utils'

interface CardProps {
  children: React.ReactNode
  className?: string
  onClick?: () => void
}

export function Card({ children, className, onClick }: CardProps) {
  return (
    <div
      className={cn(
        'bg-white border border-border rounded-lg p-6',
        onClick && 'cursor-pointer hover:border-brand/40 transition-colors duration-150',
        className,
      )}
      onClick={onClick}
    >
      {children}
    </div>
  )
}
