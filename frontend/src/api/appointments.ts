import client from './client'
import type { Appointment, Doctor } from '../types'

export const appointmentsApi = {
  list: (params?: { patient_id?: number; status?: string; page?: number; size?: number }) =>
    client.get<Appointment[]>('/appointments', { params }).then(r => r.data),

  get: (id: number) =>
    client.get<Appointment>(`/appointments/${id}`).then(r => r.data),

  create: (data: { patient_id: number; doctor_id: number; scheduled_date: string; scheduled_time: string; triage_session_id?: number; notes?: string }) =>
    client.post<Appointment>('/appointments', data).then(r => r.data),

  updateStatus: (id: number, status: string) =>
    client.patch<Appointment>(`/appointments/${id}/status`, { status }).then(r => r.data),

  // Doctor endpoints live under /doctors not /appointments/doctors
  doctors: (params?: { specialization?: string }) =>
    client.get<Doctor[]>('/doctors', { params }).then(r => r.data),

  // Returns available slots for a doctor on a given date
  slots: (doctorId: number, date?: string) =>
    client.get<{ doctor_id: number; date: string; available_slots: Array<{ time: string; available: boolean }> }>(
      `/doctors/${doctorId}/slots`,
      { params: date ? { date } : {} }
    ).then(r => r.data),
}
