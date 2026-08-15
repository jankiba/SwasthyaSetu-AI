import React, { useContext, useEffect, useState } from 'react'
import { AlertTriangle, ClipboardList, Package, Users } from 'lucide-react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { AuthContext } from '../../contexts/AuthContext'
import { dashboardApi } from '../../api/dashboard'
import { SeverityPieChart } from '../../components/charts/SeverityPieChart'
import { WeeklyActivityChart } from '../../components/charts/WeeklyActivityChart'
import { Badge } from '../../components/ui/Badge'
import type { PhcDashboardStats, MedicineStatus } from '../../types'

type BadgeVariant = 'success' | 'warning' | 'danger' | 'neutral'
const MED_BADGE: Record<MedicineStatus, BadgeVariant> = { IN_STOCK: 'success', LOW_STOCK: 'warning', OUT_OF_STOCK: 'danger' }

function StatCard({ icon, label, value, color, sub }: { icon: React.ReactNode; label: string; value: number; color: string; sub?: string }) {
  return (
    <div style={{
      background: theme.colors.surface, border: `1px solid ${theme.colors.border}`,
      borderRadius: theme.radius.lg, padding: theme.spacing.lg,
      boxShadow: theme.shadow.sm,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: theme.spacing.md, marginBottom: 8 }}>
        <div style={{ width: 44, height: 44, borderRadius: theme.radius.md, background: `${color}15`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          {icon}
        </div>
        <div>
          <p style={{ margin: 0, fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text }}>{value}</p>
          <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{label}</p>
        </div>
      </div>
      {sub && <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{sub}</p>}
    </div>
  )
}

export function PhcDashboard() {
  const auth = useContext(AuthContext)
  const [stats, setStats] = useState<PhcDashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    dashboardApi.phcStats()
      .then(setStats)
      .catch(() => setError('Failed to load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <div>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: '0 0 4px' }}>PHC Dashboard</h1>
          <p style={{ color: theme.colors.textMuted, margin: 0, fontSize: theme.font.sizes.sm }}>
            {auth?.user?.full_name} · PHC Staff
          </p>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : stats && (
          <>
            {/* Stats */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: theme.spacing.md }}>
              <StatCard icon={<Users size={22} color={theme.colors.primary} />} label="Patients Today" value={stats.patients_today} color={theme.colors.primary} />
              <StatCard icon={<AlertTriangle size={22} color={theme.colors.danger} />} label="Emergency Referrals" value={stats.emergency_referrals} color={theme.colors.danger} />
              <StatCard icon={<ClipboardList size={22} color={theme.colors.secondary} />} label="Pending Teleconsult." value={stats.pending_teleconsultations} color={theme.colors.secondary} />
              <StatCard icon={<Package size={22} color={theme.colors.warning} />} label="Low Stock Medicines" value={stats.low_stock_medicines} color={theme.colors.warning} />
            </div>

            {/* Charts row */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: theme.spacing.lg }}>
              <Card>
                <CardHeader title="Triage Distribution" />
                <SeverityPieChart data={stats.severity_distribution} />
              </Card>
              <Card>
                <CardHeader title="Weekly Activity" />
                {stats.weekly_activity?.length > 0
                  ? <WeeklyActivityChart data={stats.weekly_activity} />
                  : <p style={{ color: theme.colors.textMuted, textAlign: 'center', padding: 40 }}>No activity data</p>
                }
              </Card>
            </div>

            {/* Medicine stock */}
            <Card>
              <CardHeader title="Medicine Stock Status" action={
                <Button size="sm" variant="outline" onClick={() => window.location.href = '/phc/medicine-inventory'}>View All</Button>
              } />
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                  <thead>
                    <tr>
                      {['Medicine', 'Available Qty', 'Min Threshold', 'Status'].map(h => (
                        <th key={h} style={{ padding: '8px 14px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, background: theme.colors.surfaceAlt, borderBottom: `1px solid ${theme.colors.border}` }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {(stats.medicine_stock ?? []).slice(0, 8).map(med => (
                      <tr key={med.id} style={{ borderBottom: `1px solid ${theme.colors.border}` }}>
                        <td style={{ padding: '10px 14px', fontWeight: 600, color: theme.colors.text }}>{med.name}</td>
                        <td style={{ padding: '10px 14px', color: med.status !== 'IN_STOCK' ? theme.colors.danger : theme.colors.text, fontWeight: 700 }}>
                          {med.available_qty} {med.unit}
                        </td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{med.min_threshold} {med.unit}</td>
                        <td style={{ padding: '10px 14px' }}>
                          <Badge variant={MED_BADGE[med.status]}>{med.status.replace('_', ' ')}</Badge>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>

            {/* ASHA Worker Activity */}
            {stats.asha_activity?.length > 0 && (
              <Card>
                <CardHeader title="ASHA Worker Activity" />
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
                          <td style={{ padding: '10px 14px', fontWeight: 600, color: theme.colors.text }}>{a.asha_name}</td>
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
