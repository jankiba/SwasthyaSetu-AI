import React from 'react'
import { theme } from '../../theme'

type BadgeVariant = 'success' | 'warning' | 'danger' | 'info' | 'neutral'

interface BadgeProps {
  children: React.ReactNode
  variant?: BadgeVariant
  size?: 'sm' | 'md'
  style?: React.CSSProperties
}

const variantMap: Record<BadgeVariant, { bg: string; color: string; border: string }> = {
  success: { bg: theme.colors.successLight, color: theme.colors.success, border: '#86EFAC' },
  warning: { bg: theme.colors.warningLight, color: theme.colors.warning, border: '#FDBA74' },
  danger: { bg: theme.colors.dangerLight, color: theme.colors.danger, border: '#FCA5A5' },
  info: { bg: theme.colors.primaryLight, color: theme.colors.primary, border: '#93C5FD' },
  neutral: { bg: '#F1F5F9', color: theme.colors.textMuted, border: theme.colors.border },
}

export function Badge({ children, variant = 'neutral', size = 'sm', style }: BadgeProps) {
  const { bg, color, border } = variantMap[variant]
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '4px',
        padding: size === 'sm' ? '2px 8px' : '4px 12px',
        fontSize: size === 'sm' ? theme.font.sizes.xs : theme.font.sizes.sm,
        fontWeight: 600,
        borderRadius: theme.radius.full,
        background: bg,
        color,
        border: `1px solid ${border}`,
        whiteSpace: 'nowrap',
        ...style,
      }}
    >
      {children}
    </span>
  )
}
