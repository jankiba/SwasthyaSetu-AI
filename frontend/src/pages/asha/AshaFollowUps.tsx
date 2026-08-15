import React, { useEffect, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { CheckCircle } from 'lucide-react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { SeverityBadge } from '../../components/triage/SeverityBadge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { EmptyState } from '../../components/ui/EmptyState'
import { followupsApi } from '../../api/followups'
import type { FollowUp } from '../../types'

type BadgeVariant = 'warning' | 'success' | 'danger' | 'neutral'
const STATUS_BADGE: Record<string, BadgeVariant> = { PENDING: 'warning', COMPLETED: 'success', MISSED: 'danger', RESCHEDULED: 'neutral' }
const FILTERS = ['ALL', 'PENDING', 'COMPLETED', 'MISSED'] as const

export function AshaFollowUps() {
  const [followups, setFollowups] = useState<FollowUp[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<'ALL' | 'PENDING' | 'COMPLETED' | 'MISSED'>('ALL')
  const [completing, setCompleting] = useState<number | null>(null)

  useEffect(() => {
    followupsApi.list()
      .then(setFollowups)
      .catch(() => setError('Failed to load follow-ups'))
      .finally(() => setLoading(false))
  }, [])

  const handleComplete = async (id: number) => {
    setCompleting(id)
    try {
      const updated = await followupsApi.markComplete(id)
      setFollowups(prev => prev.map(f => f.id === id ? updated : f))
    } catch {
      setError('Failed to mark complete')
    } finally {
      setCompleting(null)
    }
  }

  const filtered = filter === 'ALL' ? followups : followups.filter(f => f.status === filter)

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>Follow-ups</h1>

        {/* Filter tabs */}
        <div style={{ display: 'flex', gap: 6 }}>
          {FILTERS.map(f => (
            <button key={f} onClick={() => setFilter(f)} style={{
              padding: '6px 16px', borderRadius: theme.radius.full, cursor: 'pointer',
              border: `1px solid ${filter === f ? theme.colors.primary : theme.colors.border}`,
              background: filter === f ? theme.colors.primary : 'transparent',
              color: filter === f ? 'white' : theme.colors.textMuted,
              fontSize: theme.font.sizes.sm, fontWeight: 600,
            }}>
              {f}
            </button>
          ))}
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card>
            <CardHeader title={`${filtered.length} Follow-ups`} />
            {filtered.length === 0 ? (
              <EmptyState title="No follow-ups" description="No follow-ups match the selected filter" />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {filtered.map(f => (
                  <div key={f.id} style={{
                    padding: theme.spacing.md, background: theme.colors.surfaceAlt,
                    borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8,
                  }}>
                    <div>
                      <p style={{ margin: '0 0 2px', fontWeight: 700, color: theme.colors.text }}>{f.patient_name}</p>
                      <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>
                        {f.patient_village} · Due {format(parseISO(f.due_date), 'MMM d, yyyy')}
                      </p>
                      {f.notes && <p style={{ margin: '4px 0 0', fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{f.notes}</p>}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      {f.severity && <SeverityBadge severity={f.severity} size="sm" showLabel={false} />}
                      <Badge variant={STATUS_BADGE[f.status] ?? 'neutral'}>{f.status}</Badge>
                      {f.status === 'PENDING' && (
                        <Button
                          size="sm"
                          variant="secondary"
                          loading={completing === f.id}
                          onClick={() => handleComplete(f.id)}
                        >
                          <CheckCircle size={14} /> Mark Done
                        </Button>
                      )}
                    </div>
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
