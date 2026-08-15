import React from 'react'
import {
  ComposedChart, Bar, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, Legend, ResponsiveContainer
} from 'recharts'
import { theme } from '../../theme'
import type { WeeklyActivity } from '../../types'
import { format, parseISO } from 'date-fns'

interface WeeklyActivityChartProps {
  data: WeeklyActivity[]
}

export function WeeklyActivityChart({ data }: WeeklyActivityChartProps) {
  const chartData = data.map(d => ({
    date: format(parseISO(d.date), 'EEE d'),
    'Triage Sessions': d.triage_sessions,
    Consultations: d.consultations,
  }))

  return (
    <ResponsiveContainer width="100%" height={220}>
      <ComposedChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke={theme.colors.border} />
        <XAxis
          dataKey="date"
          tick={{ fontSize: 12, fill: theme.colors.textMuted }}
          axisLine={false}
          tickLine={false}
        />
        <YAxis
          tick={{ fontSize: 12, fill: theme.colors.textMuted }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip
          contentStyle={{
            borderRadius: theme.radius.md,
            border: `1px solid ${theme.colors.border}`,
            fontSize: theme.font.sizes.sm,
          }}
        />
        <Legend wrapperStyle={{ fontSize: theme.font.sizes.sm }} />
        <Bar dataKey="Triage Sessions" fill={theme.colors.primary} radius={[4, 4, 0, 0]} />
        <Line type="monotone" dataKey="Consultations" stroke={theme.colors.secondary} strokeWidth={2} dot={false} />
      </ComposedChart>
    </ResponsiveContainer>
  )
}
