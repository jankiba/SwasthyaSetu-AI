import React, { useEffect, useState } from 'react'
import { Search } from 'lucide-react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card, CardHeader } from '../../components/ui/Card'
import { Input } from '../../components/ui/Input'
import { SeverityBadge } from '../../components/triage/SeverityBadge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { EmptyState } from '../../components/ui/EmptyState'
import { patientsApi } from '../../api/patients'
import type { Patient } from '../../types'

export function PhcPatients() {
  const [patients, setPatients] = useState<Patient[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')

  useEffect(() => {
    patientsApi.list({ size: 100 })
      .then(r => setPatients(r.items))
      .catch(() => setError('Failed to load patients'))
      .finally(() => setLoading(false))
  }, [])

  const filtered = patients.filter(p =>
    p.full_name.toLowerCase().includes(search.toLowerCase()) ||
    p.village.toLowerCase().includes(search.toLowerCase()) ||
    p.phone.includes(search)
  )

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>All Patients</h1>
          <div style={{ width: 300 }}>
            <Input
              placeholder="Search by name, village, phone..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              leftIcon={<Search size={16} />}
            />
          </div>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card padding="0">
            <CardHeader title={`${filtered.length} Patients`} style={{ padding: theme.spacing.lg, paddingBottom: 0 }} />
            {filtered.length === 0 ? (
              <EmptyState title="No patients found" description="No matching records" />
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                  <thead>
                    <tr>
                      {['Name', 'Age', 'Gender', 'Village', 'Phone', 'Blood Group', 'Risk Level', 'ASHA Worker'].map(h => (
                        <th key={h} style={{ padding: '8px 14px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, background: theme.colors.surfaceAlt, borderBottom: `1px solid ${theme.colors.border}`, whiteSpace: 'nowrap' }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map(p => (
                      <tr key={p.id} style={{ borderBottom: `1px solid ${theme.colors.border}` }}>
                        <td style={{ padding: '10px 14px', fontWeight: 600, color: theme.colors.text }}>{p.full_name}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.age}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.gender}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.village}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.phone}</td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.blood_group ?? '—'}</td>
                        <td style={{ padding: '10px 14px' }}>
                          {p.risk_level ? <SeverityBadge severity={p.risk_level} size="sm" /> : <span style={{ color: theme.colors.textLight }}>—</span>}
                        </td>
                        <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{p.asha_worker_id ?? '—'}</td>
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
