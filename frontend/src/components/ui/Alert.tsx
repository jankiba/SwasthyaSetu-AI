import React from 'react'
import { AlertCircle, CheckCircle, Info, XCircle, type LucideIcon } from 'lucide-react'
import { theme } from '../../theme'

type AlertVariant = 'error' | 'success' | 'warning' | 'info'

interface AlertProps {
  variant?: AlertVariant
  title?: string
  children: React.ReactNode
  style?: React.CSSProperties
}

const variantConfig: Record<AlertVariant, { bg: string; border: string; color: string; icon: LucideIcon }> = {
  error: { bg: theme.colors.dangerLight, border: '#FCA5A5', color: theme.colors.danger, icon: XCircle },
  success: { bg: theme.colors.successLight, border: '#86EFAC', color: theme.colors.success, icon: CheckCircle },
  warning: { bg: theme.colors.warningLight, border: '#FDBA74', color: theme.colors.warning, icon: AlertCircle },
  info: { bg: theme.colors.primaryLight, border: '#93C5FD', color: theme.colors.primary, icon: Info },
}

export function Alert({ variant = 'info', title, children, style }: AlertProps) {
  const { bg, border, color, icon: Icon } = variantConfig[variant]
  return (
    <div style={{
      display: 'flex', gap: theme.spacing.sm,
      padding: theme.spacing.md,
      background: bg,
      border: `1px solid ${border}`,
      borderRadius: theme.radius.md,
      ...style,
    }}>
      <Icon size={18} style={{ flexShrink: 0, marginTop: 1, color }} />
      <div>
        {title && (
          <p style={{ fontWeight: 700, color, fontSize: theme.font.sizes.sm, margin: '0 0 4px' }}>{title}</p>
        )}
        <p style={{ fontSize: theme.font.sizes.sm, color, margin: 0, lineHeight: 1.5 }}>{children}</p>
      </div>
    </div>
  )
}
