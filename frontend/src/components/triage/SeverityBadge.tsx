import React from 'react'
import { AlertTriangle, CheckCircle, AlertCircle, XCircle, type LucideIcon } from 'lucide-react'
import { theme } from '../../theme'
import type { SeverityLevel } from '../../types'

interface SeverityBadgeProps {
  severity: SeverityLevel
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
}

const config: Record<SeverityLevel, {
  icon: LucideIcon;
  label: string;
}> = {
  GREEN: { icon: CheckCircle, label: 'Mild — Home Care' },
  YELLOW: { icon: AlertCircle, label: 'Moderate — Monitor' },
  ORANGE: { icon: AlertTriangle, label: 'Significant — See Doctor' },
  RED: { icon: XCircle, label: 'Critical — Emergency' },
}

const sizeMap = {
  sm: { iconSize: 14, fontSize: theme.font.sizes.xs, padding: '2px 8px' },
  md: { iconSize: 18, fontSize: theme.font.sizes.sm, padding: '6px 14px' },
  lg: { iconSize: 24, fontSize: theme.font.sizes.lg, padding: '10px 20px' },
}

export function SeverityBadge({ severity, size = 'md', showLabel = true }: SeverityBadgeProps) {
  const colors = theme.severity[severity]
  const { icon: Icon, label } = config[severity]
  const { iconSize, fontSize, padding } = sizeMap[size]
  const isRed = severity === 'RED'

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 6,
        padding,
        borderRadius: theme.radius.full,
        background: colors.bg,
        color: colors.text,
        border: `1.5px solid ${colors.border}`,
        fontWeight: 700,
        fontSize,
        animation: isRed ? 'pulse 1.5s cubic-bezier(0.4, 0, 0.6, 1) infinite' : undefined,
      }}
    >
      <Icon size={iconSize} />
      {showLabel && label}
    </span>
  )
}
