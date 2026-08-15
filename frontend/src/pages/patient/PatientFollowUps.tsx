import React, { useEffect, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { EmptyState } from '../../components/ui/EmptyState'
import { followupsApi } from '../../api/followups'
import type { FollowUp } from '../../types'

type BadgeVariant = 'warning' | 'success' | 'danger' | 'neutral'
const STATUS_BADGE: Record<string, BadgeVariant> = {
  PENDING: 'warning', COMPLETED: 'success', MISSED: 'danger', RESCHEDULED: 'neutral',
}

export function PatientFollowUps() {
  const [followups, setFollowups] = useState<FollowUp[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    followupsApi.list()
      .then(setFollowups)
      .catch(() => setError('Failed to load follow-ups'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>
          My Follow-ups
        </h1>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card>
            <CardHeader title="Follow-up Schedule" />
            {followups.length === 0 ? (
              <EmptyState title="No follow-ups" description="Your follow-up schedule will appear here" />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {followups.map(f => (
                  <div key={f.id} style={{
                    padding: theme.spacing.md, background: theme.colors.surfaceAlt,
                    borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                  }}>
                    <div>
                      <p style={{ margin: '0 0 2px', fontWeight: 600, color: theme.colors.text, fontSize: theme.font.sizes.sm }}>
                        Due: {format(parseISO(f.due_date), 'MMMM d, yyyy')}
                      </p>
                      {f.notes && (
                        <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{f.notes}</p>
                      )}
                    </div>
                    <Badge variant={STATUS_BADGE[f.status] ?? 'neutral'}>
                      {f.status}
                    </Badge>
                  </div>
                ))}
              </div>
            )}
          </Card>
        )}
      </div>
    </PageLayout>
  )
}
