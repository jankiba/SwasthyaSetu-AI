import React from 'react'
import { theme } from '../../theme'

interface CardProps {
  children: React.ReactNode
  style?: React.CSSProperties
  padding?: string
  onClick?: () => void
  hoverable?: boolean
}

export function Card({ children, style, padding = theme.spacing.lg, onClick, hoverable = false }: CardProps) {
  return (
    <div
      onClick={onClick}
      style={{
        background: theme.colors.surface,
        border: `1px solid ${theme.colors.border}`,
        borderRadius: theme.radius.lg,
        padding,
        boxShadow: theme.shadow.sm,
        cursor: onClick ? 'pointer' : 'default',
        transition: hoverable ? 'box-shadow 0.2s, transform 0.1s' : undefined,
        ...style,
      }}
      onMouseEnter={hoverable && onClick ? e => {
        (e.currentTarget as HTMLDivElement).style.boxShadow = theme.shadow.md
        ;(e.currentTarget as HTMLDivElement).style.transform = 'translateY(-1px)'
      } : undefined}
      onMouseLeave={hoverable && onClick ? e => {
        (e.currentTarget as HTMLDivElement).style.boxShadow = theme.shadow.sm
        ;(e.currentTarget as HTMLDivElement).style.transform = 'translateY(0)'
      } : undefined}
    >
      {children}
    </div>
  )
}

interface CardHeaderProps {
  title: string
  subtitle?: string
  action?: React.ReactNode
  style?: React.CSSProperties
}

export function CardHeader({ title, subtitle, action, style }: CardHeaderProps) {
  return (
    <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: theme.spacing.md, ...style }}>
      <div>
        <h3 style={{ fontSize: theme.font.sizes.lg, fontWeight: 700, color: theme.colors.text, margin: 0 }}>
          {title}
        </h3>
        {subtitle && (
          <p style={{ fontSize: theme.font.sizes.sm, color: theme.colors.textMuted, margin: '2px 0 0' }}>
            {subtitle}
          </p>
        )}
      </div>
      {action}
    </div>
  )
}
