import React from 'react'
import { Activity } from 'lucide-react'
import { theme } from '../../theme'
import type { SeverityLevel } from '../../types'

interface SymptomListProps {
  symptoms: string[]
  severity?: SeverityLevel
}

const severityColor: Record<SeverityLevel, string> = {
  GREEN: theme.colors.success,
  YELLOW: theme.colors.accent,
  ORANGE: theme.colors.warning,
  RED: theme.colors.danger,
}

export function SymptomList({ symptoms, severity = 'GREEN' }: SymptomListProps) {
  const color = severityColor[severity]

  if (!symptoms || symptoms.length === 0) return null

  return (
    <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'flex', flexDirection: 'column', gap: 8 }}>
      {symptoms.map((symptom, i) => (
        <li
          key={i}
          style={{
            display: 'flex', alignItems: 'center', gap: theme.spacing.sm,
            padding: '8px 12px',
            background: theme.colors.surfaceAlt,
            borderRadius: theme.radius.md,
            border: `1px solid ${theme.colors.border}`,
            fontSize: theme.font.sizes.md,
            color: theme.colors.text,
          }}
        >
          <Activity size={15} color={color} style={{ flexShrink: 0 }} />
          {symptom}
        </li>
      ))}
    </ul>
  )
}
