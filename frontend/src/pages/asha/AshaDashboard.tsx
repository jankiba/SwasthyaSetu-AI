import React, { useContext, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { AlertTriangle, Calendar, ClipboardList, Package, Users } from 'lucide-react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { SeverityBadge } from '../../components/triage/SeverityBadge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { AuthContext } from '../../contexts/AuthContext'
import { dashboardApi } from '../../api/dashboard'
import { format, parseISO } from 'date-fns'
import type { AshaDashboardStats } from '../../types'

function StatCard({ icon, label, value, color, danger }: { icon: React.ReactNode; label: string; value: number; color: string; danger?: boolean }) {
  return (
    <div style={{
      background: danger ? theme.colors.dangerLight : theme.colors.surface,
      border: `1px solid ${danger ? '#FCA5A5' : theme.colors.border}`,
      borderRadius: theme.radius.lg, padding: theme.spacing.lg,
      display: 'flex', alignItems: 'center', gap: theme.spacing.md, boxShadow: theme.shadow.sm,
    }}>
      <div style={{ width: 48, height: 48, borderRadius: theme.radius.md, background: `${color}20`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {icon}
      </div>
      <div>
        <p style={{ margin: 0, fontSize: theme.font.sizes.xxl, fontWeight: 900, color: danger ? theme.colors.danger : theme.colors.text }}>{value}</p>
        <p style={{ margin: 0, fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>{label}</p>
      </div>
    </div>
  )
}

export function AshaDashboard() {
  const auth = useContext(AuthContext)
  const navigate = useNavigate()
  const [stats, setStats] = useState<AshaDashboardStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    dashboardApi.ashaStats()
      .then(setStats)
      .catch(() => setError('Failed to load dashboard'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <div>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: '0 0 4px' }}>
            ASHA Dashboard
          </h1>
          <p style={{ color: theme.colors.textMuted, margin: 0, fontSize: theme.font.sizes.sm }}>
            Welcome, {auth?.user?.full_name} {auth?.user?.village ? `· ${auth.user.village}` : ''}
          </p>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : stats && (
          <>
            {/* Stats */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: theme.spacing.md }}>
              <StatCard icon={<Users size={22} color={theme.colors.primary} />} label="Total Patients" value={stats.total_patients} color={theme.colors.primary} />
              <StatCard icon={<AlertTriangle size={22} color={theme.colors.danger} />} label="High Risk Cases" value={stats.high_risk_cases} color={theme.colors.danger} danger />
              <StatCard icon={<Calendar size={22} color={theme.colors.secondary} />} label="Today's Follow-ups" value={stats.todays_followups} color={theme.colors.secondary} />
              <StatCard icon={<ClipboardList size={22} color={theme.colors.accent} />} label="Pending Consult." value={stats.pending_consultations} color={theme.colors.accent} />
              <StatCard icon={<Package size={22} color={theme.colors.warning} />} label="Low Stock Medicines" value={stats.low_stock_medicines} color={theme.colors.warning} />
            </div>

            {/* High priority patients */}
            <Card>
              <CardHeader title="High Priority Patients" action={
                <Button size="sm" variant="outline" onClick={() => navigate('/asha/patients')}>View All</Button>
              } />
              {!stats.high_priority_patients?.length ? (
                <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, margin: 0 }}>No high-risk patients</p>
              ) : (
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                    <thead>
                      <tr>
                        {['Patient', 'Village', 'Age', 'Risk Level', 'Last Triage'].map(h => (
                          <th key={h} style={{ padding: '8px 12px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, borderBottom: `1px solid ${theme.colors.border}` }}>{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {stats.high_priority_patients.slice(0, 5).map(p => (
                        <tr key={p.id} style={{ borderBottom: `1px solid ${theme.colors.border}` }}>
                          <td style={{ padding: '8px 12px', fontWeight: 600, color: theme.colors.text }}>{p.full_name}</td>
                          <td style={{ padding: '8px 12px', color: theme.colors.textMuted }}>{p.village}</td>
                          <td style={{ padding: '8px 12px', color: theme.colors.textMuted }}>{p.age}</td>
                          <td style={{ padding: '8px 12px' }}>
                            {p.risk_level && <SeverityBadge severity={p.risk_level} size="sm" />}
                          </td>
                          <td style={{ padding: '8px 12px', color: theme.colors.textMuted, fontSize: theme.font.sizes.xs }}>
                            {p.last_triage_date ? format(parseISO(p.last_triage_date), 'MMM d') : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </Card>

            {/* Upcoming Follow-ups */}
            <Card>
              <CardHeader title="Upcoming Follow-ups" action={
                <Button size="sm" variant="outline" onClick={() => navigate('/asha/followups')}>View All</Button>
              } />
              {!stats.upcoming_followups?.length ? (
                <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, margin: 0 }}>No upcoming follow-ups</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {stats.upcoming_followups.slice(0, 4).map(f => (
                    <div key={f.id} style={{
                      padding: '10px 14px', background: theme.colors.surfaceAlt,
                      borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}>
                      <div>
                        <p style={{ margin: 0, fontWeight: 600, fontSize: theme.font.sizes.sm, color: theme.colors.text }}>{f.patient_name}</p>
                        <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{f.patient_village} · Due {format(parseISO(f.due_date), 'MMM d')}</p>
                      </div>
                      {f.severity && <SeverityBadge severity={f.severity} size="sm" />}
                    </div>
                  ))}
                </div>
              )}
            </Card>

            {/* Medicine Alerts */}
            {stats.medicine_alerts?.length > 0 && (
              <Alert variant="warning" title="Medicine Stock Alert">
                {stats.medicine_alerts.length} medicine(s) are running low.{' '}
                <button onClick={() => navigate('/asha/medicine-stock')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: theme.colors.warning, fontWeight: 700, textDecoration: 'underline' }}>
                  View Stock →
                </button>
              </Alert>
            )}
          </>
        )}
      </div>
    </PageLayout>
  )
}
