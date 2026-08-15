import React, { useEffect, useState } from 'react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { medicinesApi } from '../../api/medicines'
import type { Medicine, MedicineStatus } from '../../types'

type FilterType = 'ALL' | MedicineStatus
const FILTERS: FilterType[] = ['ALL', 'IN_STOCK', 'LOW_STOCK', 'OUT_OF_STOCK']

type BadgeVariant = 'success' | 'warning' | 'danger' | 'neutral'
const STATUS_BADGE: Record<MedicineStatus, BadgeVariant> = { IN_STOCK: 'success', LOW_STOCK: 'warning', OUT_OF_STOCK: 'danger' }

function rowBg(status: MedicineStatus) {
  if (status === 'OUT_OF_STOCK') return theme.colors.dangerLight
  if (status === 'LOW_STOCK') return theme.colors.warningLight
  return undefined
}

export function PhcMedicineInventory() {
  const [medicines, setMedicines] = useState<Medicine[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<FilterType>('ALL')
  const [restocking, setRestocking] = useState<number | null>(null)

  useEffect(() => {
    medicinesApi.list()
      .then(setMedicines)
      .catch(() => setError('Failed to load medicines'))
      .finally(() => setLoading(false))
  }, [])

  const handleRestock = async (id: number) => {
    setRestocking(id)
    try {
      await medicinesApi.requestRestock(id)
      alert('Restock request submitted!')
    } catch {
      setError('Failed to submit restock request')
    } finally {
      setRestocking(null)
    }
  }

  const filtered = filter === 'ALL' ? medicines : medicines.filter(m => m.status === filter)
  const lowCount = medicines.filter(m => m.status === 'LOW_STOCK').length
  const outCount = medicines.filter(m => m.status === 'OUT_OF_STOCK').length

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>Medicine Inventory</h1>

        {/* Summary bar */}
        <div style={{
          display: 'flex', gap: theme.spacing.md, flexWrap: 'wrap',
          padding: theme.spacing.md, background: theme.colors.surface,
          border: `1px solid ${theme.colors.border}`, borderRadius: theme.radius.lg,
        }}>
          <span style={{ fontSize: theme.font.sizes.sm, fontWeight: 700, color: theme.colors.text }}>Inventory Summary:</span>
          <span style={{ fontSize: theme.font.sizes.sm, color: theme.colors.success, fontWeight: 600 }}>
            {medicines.filter(m => m.status === 'IN_STOCK').length} in stock
          </span>
          {lowCount > 0 && <span style={{ fontSize: theme.font.sizes.sm, color: theme.colors.warning, fontWeight: 600 }}>{lowCount} low stock</span>}
          {outCount > 0 && <span style={{ fontSize: theme.font.sizes.sm, color: theme.colors.danger, fontWeight: 600 }}>{outCount} out of stock</span>}
        </div>

        {/* Alerts */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {outCount > 0 && <Alert variant="error">{outCount} medicine(s) are completely out of stock. Please restock immediately.</Alert>}
          {lowCount > 0 && <Alert variant="warning">{lowCount} medicine(s) are running low on stock.</Alert>}
        </div>

        {/* Filters */}
        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
          {FILTERS.map(f => (
            <button key={f} onClick={() => setFilter(f)} style={{
              padding: '6px 14px', borderRadius: theme.radius.full, cursor: 'pointer',
              border: `1px solid ${filter === f ? theme.colors.primary : theme.colors.border}`,
              background: filter === f ? theme.colors.primary : 'transparent',
              color: filter === f ? 'white' : theme.colors.textMuted,
              fontSize: theme.font.sizes.sm, fontWeight: 600,
            }}>
              {f.replace(/_/g, ' ')}
            </button>
          ))}
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card padding="0">
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: theme.font.sizes.sm }}>
                <thead>
                  <tr>
                    {['Name', 'Generic Name', 'Category', 'Available Qty', 'Min Threshold', 'Status', 'Expiry', 'Actions'].map(h => (
                      <th key={h} style={{ padding: '10px 14px', textAlign: 'left', color: theme.colors.textMuted, fontWeight: 600, background: theme.colors.surfaceAlt, borderBottom: `1px solid ${theme.colors.border}`, whiteSpace: 'nowrap' }}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {filtered.map(med => (
                    <tr key={med.id} style={{ borderBottom: `1px solid ${theme.colors.border}`, background: rowBg(med.status) }}>
                      <td style={{ padding: '10px 14px', fontWeight: 700, color: theme.colors.text }}>{med.name}</td>
                      <td style={{ padding: '10px 14px', color: theme.colors.textMuted, fontSize: theme.font.sizes.xs }}>{med.generic_name ?? '—'}</td>
                      <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{med.category}</td>
                      <td style={{ padding: '10px 14px', fontWeight: 700, color: med.status !== 'IN_STOCK' ? theme.colors.danger : theme.colors.text }}>
                        {med.available_qty} {med.unit}
                      </td>
                      <td style={{ padding: '10px 14px', color: theme.colors.textMuted }}>{med.min_threshold} {med.unit}</td>
                      <td style={{ padding: '10px 14px' }}>
                        <Badge variant={STATUS_BADGE[med.status]}>{med.status.replace(/_/g, ' ')}</Badge>
                      </td>
                      <td style={{ padding: '10px 14px', color: theme.colors.textMuted, fontSize: theme.font.sizes.xs }}>
                        {med.expiry_date ?? '—'}
                      </td>
                      <td style={{ padding: '10px 14px' }}>
                        {med.status !== 'IN_STOCK' && (
                          <Button size="sm" variant="outline" loading={restocking === med.id} onClick={() => handleRestock(med.id)}>
                            Restock
                          </Button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </PageLayout>
  )
}
