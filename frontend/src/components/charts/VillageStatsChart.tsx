import React from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { theme } from '../../theme'

interface VillageData {
  village: string
  patients: number
  high_risk: number
}

interface VillageStatsChartProps {
  data: VillageData[]
}

export function VillageStatsChart({ data }: VillageStatsChartProps) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart
        data={data}
        layout="vertical"
        margin={{ top: 8, right: 16, left: 80, bottom: 0 }}
      >
        <CartesianGrid strokeDasharray="3 3" stroke={theme.colors.border} horizontal={false} />
        <XAxis type="number" tick={{ fontSize: 12, fill: theme.colors.textMuted }} axisLine={false} tickLine={false} />
        <YAxis
          type="category"
          dataKey="village"
          tick={{ fontSize: 12, fill: theme.colors.textMuted }}
          axisLine={false}
          tickLine={false}
          width={75}
        />
        <Tooltip
          contentStyle={{
            borderRadius: theme.radius.md,
            border: `1px solid ${theme.colors.border}`,
            fontSize: theme.font.sizes.sm,
          }}
        />
        <Bar dataKey="patients" name="Total Patients" fill={theme.colors.primary} radius={[0, 4, 4, 0]}>
          {data.map((_, i) => <Cell key={i} fill={theme.colors.primary} />)}
        </Bar>
        <Bar dataKey="high_risk" name="High Risk" fill={theme.colors.danger} radius={[0, 4, 4, 0]}>
          {data.map((_, i) => <Cell key={i} fill={theme.colors.danger} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
