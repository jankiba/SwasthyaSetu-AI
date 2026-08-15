import React from 'react'
import { theme } from '../../theme'

interface EmptyStateProps {
  icon?: React.ReactNode
  title: string
  description?: string
  action?: React.ReactNode
}

export function EmptyState({ icon, title, description, action }: EmptyStateProps) {
  return (
    <div style={{
      display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
      padding: theme.spacing.xxl, textAlign: 'center', gap: theme.spacing.md,
    }}>
      {icon && (
        <div style={{ color: theme.colors.textLight, marginBottom: theme.spacing.sm }}>
          {icon}
        </div>
      )}
      <h3 style={{ fontSize: theme.font.sizes.lg, fontWeight: 700, color: theme.colors.text, margin: 0 }}>
        {title}
      </h3>
      {description && (
        <p style={{ fontSize: theme.font.sizes.md, color: theme.colors.textMuted, margin: 0, maxWidth: 360 }}>
          {description}
        </p>
      )}
      {action}
    </div>
  )
}
