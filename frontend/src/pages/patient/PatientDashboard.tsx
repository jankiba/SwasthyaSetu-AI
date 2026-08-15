import React, { useContext, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Activity, Calendar, ClipboardList, Plus } from 'lucide-react'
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
import type { Appointment, FollowUp, TriageResponse } from '../../types'

interface PatientStats {
  upcoming_appointments: Appointment[]
  recent_triage: TriageResponse[]
  pending_followups: FollowUp[]
}

function StatCard({ icon, label, value, color }: { icon: React.ReactNode; label: string; value: number | string; color: string }) {
  return (
    <div style={{
      background: theme.colors.surface, border: `1px solid ${theme.colors.border}`,
      borderRadius: theme.radius.lg, padding: theme.spacing.lg,
      display: 'flex', alignItems: 'center', gap: theme.spacing.md,
      boxShadow: theme.shadow.sm,
    }}>
      <div style={{ width: 48, height: 48, borderRadius: theme.radius.md, background: `${color}15`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {icon}
      </div>
      <div>
        <p style={{ margin: 0, fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text }}>{value}</p>
        <p style={{ margin: 0, fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>{label}</p>
      </div>
    </div>
  )
}

export function PatientDashboard() {
  const auth = useContext(AuthContext)
  const navigate = useNavigate()
  const [stats, setStats] = useState<PatientStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    dashboardApi.patientStats()
      .then(setStats)
      .catch(() => setError('Failed to load dashboard data'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        {/* Welcome */}
        <div style={{
          background: `linear-gradient(135deg, ${theme.colors.primary} 0%, #0E4D80 100%)`,
          borderRadius: theme.radius.xl, padding: theme.spacing.xl, color: 'white',
          display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12,
        }}>
          <div>
            <p style={{ margin: '0 0 4px', opacity: 0.8, fontSize: theme.font.sizes.sm }}>Welcome back</p>
            <h1 style={{ margin: 0, fontSize: theme.font.sizes.xxl, fontWeight: 900 }}>
              {auth?.user?.full_name ?? 'Patient'}
            </h1>
          </div>
          <Button
            variant="outline"
            onClick={() => navigate('/triage')}
            style={{ background: 'white', color: theme.colors.primary, border: 'none' }}
          >
            <Plus size={16} /> New Health Check
          </Button>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <>
            {/* Stat Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: theme.spacing.md }}>
              <StatCard icon={<Calendar size={22} color={theme.colors.primary} />} label="Upcoming Appointments" value={stats?.upcoming_appointments?.length ?? 0} color={theme.colors.primary} />
              <StatCard icon={<Activity size={22} color={theme.colors.secondary} />} label="Triage Records" value={stats?.recent_triage?.length ?? 0} color={theme.colors.secondary} />
              <StatCard icon={<ClipboardList size={22} color={theme.colors.accent} />} label="Pending Follow-ups" value={stats?.pending_followups?.length ?? 0} color={theme.colors.accent} />
            </div>

            {/* Upcoming Appointments */}
            <Card>
              <CardHeader title="Upcoming Appointments" action={
                <Button size="sm" variant="outline" onClick={() => navigate('/patient/appointments')}>View All</Button>
              } />
              {!stats?.upcoming_appointments?.length ? (
                <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, margin: 0 }}>No upcoming appointments</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {stats.upcoming_appointments.slice(0, 3).map(apt => (
                    <div key={apt.id} style={{
                      padding: '10px 14px', background: theme.colors.surfaceAlt,
                      borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}>
                      <div>
                        <p style={{ margin: 0, fontWeight: 700, fontSize: theme.font.sizes.sm, color: theme.colors.text }}>{apt.doctor_name}</p>
                        <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>
                          {format(parseISO(apt.scheduled_at), 'MMM d, yyyy h:mm a')}
                        </p>
                      </div>
                      <span style={{
                        padding: '2px 8px', borderRadius: theme.radius.full,
                        background: theme.colors.successLight, color: theme.colors.success,
                        fontSize: theme.font.sizes.xs, fontWeight: 700,
                      }}>Scheduled</span>
                    </div>
                  ))}
                </div>
              )}
            </Card>

            {/* Recent Triage */}
            <Card>
              <CardHeader title="Recent Triage Results" action={
                <Button size="sm" variant="outline" onClick={() => navigate('/triage')}>New Check</Button>
              } />
              {!stats?.recent_triage?.length ? (
                <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, margin: 0 }}>No triage records yet</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                  {stats.recent_triage.slice(0, 3).map(tr => (
                    <div key={tr.id} style={{
                      padding: '10px 14px', background: theme.colors.surfaceAlt,
                      borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}>
                      <div>
                        <p style={{ margin: 0, fontSize: theme.font.sizes.sm, color: theme.colors.text, fontWeight: 600 }}>
                          {(tr.extracted_symptoms ?? []).slice(0, 2).join(', ')}
                        </p>
                        <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>
                          {format(parseISO(tr.created_at), 'MMM d, yyyy')}
                        </p>
                      </div>
                      <SeverityBadge severity={tr.severity} size="sm" />
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </>
        )}
      </div>
    </PageLayout>
  )
}
