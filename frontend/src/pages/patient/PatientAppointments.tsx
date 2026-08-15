import React, { useEffect, useState } from 'react'
import { format, parseISO } from 'date-fns'
import { Plus } from 'lucide-react'
import { theme } from '../../theme'
import { PageLayout } from '../../components/layout/PageLayout'
import { Card } from '../../components/ui/Card'
import { Button } from '../../components/ui/Button'
import { Badge } from '../../components/ui/Badge'
import { PageSpinner } from '../../components/ui/Spinner'
import { Alert } from '../../components/ui/Alert'
import { Modal } from '../../components/ui/Modal'
import { EmptyState } from '../../components/ui/EmptyState'
import { appointmentsApi } from '../../api/appointments'
import type { Appointment, Doctor } from '../../types'

interface SlotItem { time: string; available: boolean }

type BadgeVariant = 'success' | 'neutral' | 'danger' | 'warning'
const STATUS_BADGE: Record<string, BadgeVariant> = {
  SCHEDULED: 'success', COMPLETED: 'neutral', CANCELLED: 'danger', NO_SHOW: 'warning',
}

export function PatientAppointments() {
  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [bookOpen, setBookOpen] = useState(false)
  const [selectedDate, setSelectedDate] = useState<string>(() => new Date().toISOString().slice(0, 10))

  // Booking state
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null)
  const [availableSlots, setAvailableSlots] = useState<SlotItem[]>([])
  const [selectedSlot, setSelectedSlot] = useState<SlotItem | null>(null)
  const [bookStep, setBookStep] = useState<'doctors' | 'slots' | 'confirm' | 'done'>('doctors')
  const [bookLoading, setBookLoading] = useState(false)
  const [bookError, setBookError] = useState<string | null>(null)

  useEffect(() => {
    appointmentsApi.list()
      .then(setAppointments)
      .catch(() => setError('Failed to load appointments'))
      .finally(() => setLoading(false))
  }, [])

  const openBooking = () => {
    setBookStep('doctors')
    setSelectedDoctor(null)
    setSelectedSlot(null)
    setBookError(null)
    setBookOpen(true)
    setBookLoading(true)
    appointmentsApi.doctors()
      .then(setDoctors)
      .catch(() => setBookError('Failed to load doctors'))
      .finally(() => setBookLoading(false))
  }

  const selectDoctor = async (doc: Doctor) => {
    setSelectedDoctor(doc)
    setBookLoading(true)
    try {
      const data = await appointmentsApi.slots(doc.id, selectedDate)
      setAvailableSlots(data.available_slots.filter(s => s.available))
      setBookStep('slots')
    } catch { setBookError('Failed to load slots') }
    finally { setBookLoading(false) }
  }

  const confirmBooking = async () => {
    if (!selectedDoctor || !selectedSlot) return
    setBookLoading(true)
    try {
      const apt = await appointmentsApi.create({
        patient_id: 0, // Will be set server-side from auth token context; 0 is fallback
        doctor_id: selectedDoctor.id,
        scheduled_date: selectedDate,
        scheduled_time: selectedSlot.time,
      })
      setAppointments(prev => [apt, ...prev])
      setBookStep('done')
    } catch { setBookError('Booking failed') }
    finally { setBookLoading(false) }
  }

  return (
    <PageLayout>
      <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xl }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.text, margin: 0 }}>
            My Appointments
          </h1>
          <Button onClick={openBooking}><Plus size={16} /> Book Appointment</Button>
        </div>

        {loading ? <PageSpinner /> : error ? <Alert variant="error">{error}</Alert> : (
          <Card>
            {appointments.length === 0 ? (
              <EmptyState title="No appointments" description="Book a teleconsultation to get started" action={<Button onClick={openBooking}>Book Now</Button>} />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {appointments.map(apt => (
                  <div key={apt.id} style={{
                    padding: theme.spacing.md, background: theme.colors.surfaceAlt,
                    borderRadius: theme.radius.md, border: `1px solid ${theme.colors.border}`,
                    display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start',
                  }}>
                    <div>
                      <p style={{ margin: '0 0 2px', fontWeight: 700, color: theme.colors.text }}>{apt.doctor_name}</p>
                      <p style={{ margin: '0 0 4px', fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>
                        {format(parseISO(apt.scheduled_at), 'MMMM d, yyyy • h:mm a')}
                      </p>
                      {apt.reason && <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{apt.reason}</p>}
                    </div>
                    <Badge variant={STATUS_BADGE[apt.status] ?? 'neutral'}>
                      {apt.status.replace('_', ' ')}
                    </Badge>
                  </div>
                ))}
              </div>
            )}
          </Card>
        )}

        {/* Booking Modal */}
        <Modal open={bookOpen} onClose={() => setBookOpen(false)} title="Book Teleconsultation" maxWidth={520}>
          {bookError && <Alert variant="error" style={{ marginBottom: 12 }}>{bookError}</Alert>}
          {bookLoading ? (
            <div style={{ textAlign: 'center', padding: 24 }}><PageSpinner /></div>
          ) : bookStep === 'doctors' ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {doctors.map(doc => (
                <button key={doc.id} onClick={() => selectDoctor(doc)} style={{
                  padding: '12px 16px', borderRadius: theme.radius.md, cursor: 'pointer',
                  border: `1px solid ${theme.colors.border}`, background: theme.colors.surface, textAlign: 'left',
                }}>
                  <p style={{ margin: '0 0 2px', fontWeight: 700, color: theme.colors.text }}>{doc.full_name}</p>
                  <p style={{ margin: 0, fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>{doc.specialization}</p>
                </button>
              ))}
            </div>
          ) : bookStep === 'slots' && selectedDoctor ? (
            <div>
              <button onClick={() => setBookStep('doctors')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: theme.colors.primary, marginBottom: 12 }}>← Back</button>
              <p style={{ marginBottom: 12, color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>Available slots with Dr. {selectedDoctor.full_name} on {selectedDate}</p>
              {availableSlots.length === 0 ? (
                <p style={{ color: theme.colors.textMuted, textAlign: 'center' }}>No slots available.</p>
              ) : (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                  {availableSlots.map(slot => (
                    <button key={slot.time} onClick={() => { setSelectedSlot(slot); setBookStep('confirm') }} style={{
                      padding: 10, borderRadius: theme.radius.md, cursor: 'pointer',
                      border: `1px solid ${theme.colors.primary}`, background: theme.colors.primaryLight,
                      color: theme.colors.primary, fontSize: theme.font.sizes.sm, fontWeight: 600,
                    }}>
                      {slot.time}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ) : bookStep === 'confirm' && selectedDoctor && selectedSlot ? (
            <div>
              <p style={{ marginBottom: 16 }}>Confirm appointment with Dr. {selectedDoctor.full_name}</p>
              <p style={{ fontWeight: 700, color: theme.colors.primary }}>{selectedDate} at {selectedSlot.time}</p>
              <div style={{ display: 'flex', gap: 8, marginTop: 16 }}>
                <Button variant="outline" onClick={() => setBookStep('slots')}>Back</Button>
                <Button loading={bookLoading} onClick={confirmBooking}>Confirm</Button>
              </div>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '20px 0' }}>
              <p style={{ fontWeight: 700, color: theme.colors.success, fontSize: theme.font.sizes.lg }}>✓ Appointment Booked!</p>
              <Button onClick={() => setBookOpen(false)} style={{ marginTop: 12 }}>Done</Button>
            </div>
          )}
        </Modal>
      </div>
    </PageLayout>
  )
}
