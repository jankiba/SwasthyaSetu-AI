import React from 'react'
import { PieChart, Pie, Cell, Legend, Tooltip, ResponsiveContainer } from 'recharts'
import { theme } from '../../theme'
import type { SeverityLevel } from '../../types'

interface SeverityPieChartProps {
  data: Partial<Record<SeverityLevel, number>>
}

const COLORS: Record<SeverityLevel, string> = {
  GREEN: theme.severity.GREEN.badge,
  YELLOW: theme.severity.YELLOW.badge,
  ORANGE: theme.severity.ORANGE.badge,
  RED: theme.severity.RED.badge,
}

const LABELS: Record<SeverityLevel, string> = {
  GREEN: 'Mild',
  YELLOW: 'Moderate',
  ORANGE: 'Significant',
  RED: 'Critical',
}

export function SeverityPieChart({ data }: SeverityPieChartProps) {
  const chartData = (Object.keys(data) as SeverityLevel[])
    .filter(key => (data[key] ?? 0) > 0)
    .map(key => ({ name: LABELS[key], value: data[key]!, color: COLORS[key] }))

  if (chartData.length === 0) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 200, color: theme.colors.textMuted }}>
        No triage data
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={200}>
      <PieChart>
        <Pie
          data={chartData}
          dataKey="value"
          nameKey="name"
          cx="50%"
          cy="50%"
          outerRadius={70}
          label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
          labelLine={false}
        >
          {chartData.map((entry, index) => (
            <Cell key={index} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip formatter={(val: number) => [`${val} cases`]} />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  )
}
