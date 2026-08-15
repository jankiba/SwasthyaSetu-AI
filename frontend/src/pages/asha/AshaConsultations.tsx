import React, { useEffect, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { EmptyState } from '../../components/ui/EmptyState'
import { appointmentsApi } from '../../api/appointments'
import type { Appointment } from '../../types'

type BadgeVariant = 'success' | 'neutral' | 'danger' | 'warning'
const STATUS_BADGE: Record<string, BadgeVariant> = { SCHEDULED: 'success', COMPLETED: 'neutral', CANCELLED: 'danger', NO_SHOW: 'warning' }

export function AshaConsultations() {
  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    appointmentsApi.list()
      .then(setAppointments)
      .catch(() => setError('Failed to load consultations'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>Consultations</h1>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card>
            <CardHeader title={`${appointments.length} Consultations`} />
            {appointments.length === 0 ? (
              <EmptyState title="No consultations" description="Teleconsultation records will appear here" />
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                  <thead>
                    <tr>
                      {['Patient', 'Doctor', 'Scheduled', 'Status', 'Notes'].map(h => (
                        <th key={h} style={{ padding: '8px 14px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, background: theme.colors.surfaceAlt, borderBottom: `1px solid ${theme.colors.border}` }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {appointments.map(a => (
                      <tr key={a.id} style={{ borderBottom: `1px solid ${theme.colors.border}` }}>
                        <td style={{ padding: '10px 14px', fontWeight: 600, color: theme.colors.text }}>{a.patient_name}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{a.doctor_name}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted, fontSize: theme.font.sizes.xs }}>
                          {format(parseISO(a.scheduled_at), 'MMM d · h:mm a')}
                        </td>
                        <td style={{ padding: '10px 14px' }}>
                          <Badge variant={STATUS_BADGE[a.status] ?? 'neutral'}>{a.status}</Badge>
                        </td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted, fontSize: theme.font.sizes.xs }}>{a.notes ?? '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        )}
      </div>
    </PageLayout>
  )
}
