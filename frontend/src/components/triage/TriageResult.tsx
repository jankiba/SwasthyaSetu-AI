import React, { useContext, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  BookOpen, ChevronDown, ChevronUp, Clock, Save, CheckCircle
} from 'lucide-react'
import { theme } from '../../theme'
import type { TriageResponse } from '../../types'
import { SeverityBadge } from './SeverityBadge'
import { SymptomList } from './SymptomList'
import { Button } from '../ui/Button'
import { Alert } from '../ui/Alert'
import { Modal } from '../ui/Modal'
import { LanguageContext } from '../../contexts/LanguageContext'
import { appointmentsApi } from '../../api/appointments'
import type { Doctor } from '../../types'

interface TriageResultProps {
  result: TriageResponse
  onSave?: () => void
}

interface SlotItem { time: string; available: boolean }

function BookingModal({ open, onClose, triageId, patientId }: { open: boolean; onClose: () => void; triageId: number; patientId?: number }) {
  const [step, setStep] = useState<'doctors' | 'slots' | 'confirm' | 'done'>('doctors')
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null)
  const [availableSlots, setAvailableSlots] = useState<SlotItem[]>([])
  const [selectedSlot, setSelectedSlot] = useState<SlotItem | null>(null)
  const [selectedDate, setSelectedDate] = useState<string>(() => new Date().toISOString().slice(0, 10))
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  React.useEffect(() => {
    if (!open) return
    setStep('doctors')
    setSelectedDoctor(null)
    setSelectedSlot(null)
    setLoading(true)
    appointmentsApi.doctors()
      .then(setDoctors)
      .catch(() => setError('Could not load doctors'))
      .finally(() => setLoading(false))
  }, [open])

  const handleSelectDoctor = async (doc: Doctor) => {
    setSelectedDoctor(doc)
    setLoading(true)
    try {
      const data = await appointmentsApi.slots(doc.id, selectedDate)
      setAvailableSlots(data.available_slots.filter(s => s.available))
      setStep('slots')
    } catch {
      setError('Could not load time slots')
    } finally {
      setLoading(false)
    }
  }

  const handleConfirm = async () => {
    if (!selectedDoctor || !selectedSlot) return
    setLoading(true)
    try {
      await appointmentsApi.create({
        patient_id: patientId ?? 0,
        doctor_id: selectedDoctor.id,
        scheduled_date: selectedDate,
        scheduled_time: selectedSlot.time,
        triage_session_id: triageId,
      })
      setStep('done')
    } catch {
      setError('Booking failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Modal open={open} onClose={onClose} title="Book Teleconsultation" maxWidth={520}>
      {error && <Alert variant="error" style={{ marginBottom: 16 }}>{error}</Alert>}

      {step === 'doctors' && (
        <div>
          <p style={{ marginBottom: 16, color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>
            Select a doctor for your teleconsultation
          </p>
          {loading ? (
            <p style={{ textAlign: 'center', color: theme.colors.textMuted }}>Loading doctors...</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {doctors.map(doc => (
                <button
                  key={doc.id}
                  onClick={() => handleSelectDoctor(doc)}
                  style={{
                    padding: '12px 16px', borderRadius: theme.radius.md,
                    border: `1px solid ${theme.colors.border}`,
                    background: theme.colors.surface,
                    cursor: 'pointer', textAlign: 'left',
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                  }}
                >
                  <div>
                    <p style={{ margin: 0, fontWeight: 700, color: theme.colors.text }}>{doc.full_name}</p>
                    <p style={{ margin: 0, fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>{doc.specialization}</p>
                  </div>
                  <span style={{ fontSize: theme.font.sizes.xs, color: theme.colors.primary }}>
                    Available
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {step === 'slots' && selectedDoctor && (
        <div>
          <button onClick={() => setStep('doctors')} style={{ background: 'none', border: 'none', cursor: 'pointer', color: theme.colors.primary, marginBottom: 12, fontSize: theme.font.sizes.sm }}>
            ← Back to Doctors
          </button>
          <p style={{ marginBottom: 8, color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>
            Select an available time slot with Dr. {selectedDoctor.full_name} on {selectedDate}
          </p>
          {availableSlots.length === 0 ? (
            <p style={{ color: theme.colors.textMuted, textAlign: 'center', padding: 16 }}>No slots available for this date.</p>
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
              {availableSlots.map(slot => (
                <button
                  key={slot.time}
                  onClick={() => { setSelectedSlot(slot); setStep('confirm') }}
                  style={{
                    padding: '10px', borderRadius: theme.radius.md,
                    border: `1px solid ${theme.colors.primary}`,
                    background: theme.colors.primaryLight,
                    cursor: 'pointer', color: theme.colors.primary,
                    fontSize: theme.font.sizes.sm, fontWeight: 600,
                  }}
                >
                  {slot.time}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {step === 'confirm' && selectedDoctor && selectedSlot && (
        <div>
          <p style={{ marginBottom: 16, fontSize: theme.font.sizes.md, color: theme.colors.text }}>
            Confirm your appointment:
          </p>
          <div style={{ background: theme.colors.surfaceAlt, borderRadius: theme.radius.md, padding: 16, marginBottom: 16 }}>
            <p style={{ margin: '0 0 6px', fontWeight: 700, color: theme.colors.text }}>Dr. {selectedDoctor.full_name}</p>
            <p style={{ margin: 0, color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>{selectedDoctor.specialization}</p>
            <p style={{ margin: '8px 0 0', color: theme.colors.primary, fontWeight: 600 }}>
              {selectedDate} at {selectedSlot.time}
            </p>
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <Button variant="outline" onClick={() => setStep('slots')}>Back</Button>
            <Button loading={loading} onClick={handleConfirm}>Confirm Appointment</Button>
          </div>
        </div>
      )}

      {step === 'done' && (
        <div style={{ textAlign: 'center', padding: '24px 0' }}>
          <CheckCircle size={48} color={theme.colors.success} style={{ marginBottom: 12 }} />
          <h3 style={{ fontWeight: 700, color: theme.colors.text, marginBottom: 8 }}>Appointment Booked!</h3>
          <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, marginBottom: 16 }}>
            Your teleconsultation has been scheduled. You will receive a reminder.
          </p>
          <Button onClick={onClose}>Done</Button>
        </div>
      )}
    </Modal>
  )
}

export function TriageResult({ result, onSave }: TriageResultProps) {
  const lang = useContext(LanguageContext)
  const t = lang?.t ?? ((k: string) => k)
  const navigate = useNavigate()
  const [reasoningOpen, setReasoningOpen] = useState(false)
  const [bookingOpen, setBookingOpen] = useState(false)
  const severityColors = theme.severity[result.severity]

  return (
    <div style={{ maxWidth: 680, margin: '0 auto', display: 'flex', flexDirection: 'column', gap: theme.spacing.lg }}>
      {/* Severity header */}
      <div style={{
        background: severityColors.bg,
        border: `2px solid ${severityColors.border}`,
        borderRadius: theme.radius.xl,
        padding: theme.spacing.xl,
        textAlign: 'center',
      }}>
        <p style={{ fontSize: theme.font.sizes.sm, fontWeight: 600, color: theme.colors.textMuted, marginBottom: 12 }}>
          {t('result.severity')}
        </p>
        <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 12 }}>
          <SeverityBadge severity={result.severity} size="lg" />
        </div>
      </div>

      {/* Symptoms */}
      <div>
        <h3 style={{ fontSize: theme.font.sizes.md, fontWeight: 700, color: theme.colors.text, marginBottom: 12 }}>
          {t('result.symptoms')}
        </h3>
        <SymptomList symptoms={result.extracted_symptoms ?? []} severity={result.severity} />
      </div>

      {/* Duration */}
      {result.duration_description && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>
          <Clock size={16} />
          <span>{t('result.duration')}: <strong>{result.duration_description}</strong></span>
        </div>
      )}

      {/* Recommended action */}
      <div style={{
        background: theme.colors.primaryLight,
        border: `1px solid #93C5FD`,
        borderRadius: theme.radius.lg,
        padding: theme.spacing.lg,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
          <BookOpen size={18} color={theme.colors.primary} />
          <h3 style={{ fontSize: theme.font.sizes.md, fontWeight: 700, color: theme.colors.primary, margin: 0 }}>
            {t('result.action')}
          </h3>
        </div>
        <p style={{ color: theme.colors.text, fontSize: theme.font.sizes.md, margin: 0, lineHeight: 1.6 }}>
          {result.recommended_action}
        </p>
      </div>

      {/* Collapsible reasoning */}
      <div>
        <button
          onClick={() => setReasoningOpen(p => !p)}
          style={{
            display: 'flex', alignItems: 'center', gap: 8,
            background: 'none', border: 'none', cursor: 'pointer',
            color: theme.colors.primary, fontWeight: 600, fontSize: theme.font.sizes.sm,
            padding: 0,
          }}
        >
          {reasoningOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          {t('result.reasoning')}
        </button>
        {reasoningOpen && (
          <p style={{
            marginTop: 12, padding: theme.spacing.md,
            background: theme.colors.surfaceAlt,
            border: `1px solid ${theme.colors.border}`,
            borderRadius: theme.radius.md,
            fontSize: theme.font.sizes.sm,
            color: theme.colors.textMuted,
            lineHeight: 1.7,
          }}>
            {result.reasoning_summary || result.ai_explanation || 'No additional reasoning available.'}
          </p>
        )}
      </div>

      {/* Doctor recommendation */}
      {result.requires_doctor && (
        <Alert variant="warning" title={t('result.doctor_consult')}>
          Based on your symptoms, a consultation with a qualified doctor is recommended.
        </Alert>
      )}

      {/* Disclaimer */}
      <Alert variant="warning">
        {t('result.disclaimer')}
      </Alert>

      {/* Action buttons */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: theme.spacing.sm }}>
        {result.requires_doctor && (
          <Button onClick={() => setBookingOpen(true)}>
            {t('result.book')}
          </Button>
        )}
        {result.severity === 'RED' && (
          <Button variant="danger" onClick={() => navigate('/emergency', { state: { result } })}>
            {t('result.emergency')}
          </Button>
        )}
        {onSave && (
          <Button variant="outline" onClick={onSave}>
            <Save size={16} /> {t('result.save')}
          </Button>
        )}
        <Button variant="ghost" onClick={() => navigate('/triage')}>
          {t('result.back')}
        </Button>
      </div>

      <BookingModal open={bookingOpen} onClose={() => setBookingOpen(false)} triageId={result.id} patientId={result.patient_id} />
    </div>
  )
}
