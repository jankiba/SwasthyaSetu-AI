import React, { useEffect, useState } from 'react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { SeverityPieChart } from '../../components/charts/SeverityPieChart'
import { WeeklyActivityChart } from '../../components/charts/WeeklyActivityChart'
import { dashboardApi } from '../../api/dashboard'
import type { PhcDashboardStats } from '../../types'

export function PhcReports() {
  const [stats, setStats] = useState<PhcDashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    dashboardApi.phcStats()
      .then(setStats)
      .catch(() => setError('Failed to load report data'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <div>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: '0 0 4px' }}>
            Reports & Analytics
          </h1>
          <p style={{ color: theme.colors.textMuted, margin: 0, fontSize: theme.font.sizes.sm }}>
            Health data overview for your PHC region
          </p>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : stats && (
          <>
            {/* Summary cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: theme.spacing.md }}>
              {([
                { label: 'Patients Today', value: stats.patients_today },
                { label: 'Emergencies', value: stats.emergency_referrals },
                { label: 'Teleconsults', value: stats.pending_teleconsultations },
                { label: 'Total Triage', value: Object.values(stats.severity_distribution ?? {}).reduce((a, b) => a + b, 0) },
              ] as { label: string; value: number }[]).map(({ label, value }) => (
                <div key={label} style={{
                  background: theme.colors.surface, border: `1px solid ${theme.colors.border}`,
                  borderRadius: theme.radius.lg, padding: theme.spacing.lg, textAlign: 'center', boxShadow: theme.shadow.sm,
                }}>
                  <p style={{ margin: '0 0 4px', fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.primary }}>{value}</p>
                  <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{label}</p>
                </div>
              ))}
            </div>

            {/* Charts */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: theme.spacing.lg }}>
              <Card>
                <CardHeader title="Severity Distribution" subtitle="Triage cases by severity level" />
                <SeverityPieChart data={stats.severity_distribution} />
              </Card>
              <Card>
                <CardHeader title="Weekly Activity" subtitle="Triage sessions and consultations" />
                {stats.weekly_activity?.length > 0
                  ? <WeeklyActivityChart data={stats.weekly_activity} />
                  : <p style={{ color: theme.colors.textMuted, textAlign: 'center', padding: 40 }}>No activity data</p>}
              </Card>
            </div>

            {/* ASHA Worker Activity Table */}
            {stats.asha_activity?.length > 0 && (
              <Card>
                <CardHeader title="ASHA Worker Performance" />
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                    <thead>
                      <tr>
                        {['ASHA Worker', 'Patients Visited', 'Triage Sessions', 'Follow-ups Done'].map(h => (
                          <th key={h} style={{ padding: '8px 14px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, background: theme.colors.surfaceAlt, borderBottom: `1px solid ${theme.colors.border}` }}>{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {stats.asha_activity.map((a, i) => (
                        <tr key={i} style={{ borderBottom: `1px solid ${theme.colors.border}` }}>
                          <td style={{ padding: '10px 14px', fontWeight: 700, color: theme.colors.text }}>{a.asha_name}</td>
                          <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{a.patients_visited}</td>
                          <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{a.triage_sessions}</td>
                          <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{a.followups_completed}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Card>
            )}
          </>
        )}
      </div>
    </PageLayout>
  )
}
