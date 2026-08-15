import React from 'react'
import { theme } from '../../theme'

interface SpinnerProps {
  size?: number
  color?: string
  label?: string
}

export function Spinner({ size = 32, color = theme.colors.primary, label = 'Loading...' }: SpinnerProps) {
  return (
    <div style={{ display: 'inline-flex', flexDirection: 'column', alignItems: 'center', gap: theme.spacing.sm }}>
      <div
        style={{
          width: size,
          height: size,
          border: `3px solid ${theme.colors.border}`,
          borderTopColor: color,
          borderRadius: '50%',
          animation: 'spin 0.7s linear infinite',
        }}
      />
      {label && <span style={{ fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{label}</span>}
    </div>
  )
}

export function PageSpinner() {
  return (
    <div style={{
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      minHeight: '300px', width: '100%',
    }}>
      <Spinner size={40} />
    </div>
  )
}
