import client from './client'
import type { Patient, PaginatedResponse } from '../types'

export const patientsApi = {
  list: (params?: { page?: number; size?: number; search?: string; village?: string }) =>
    client.get<PaginatedResponse<Patient>>('/patients', { params }).then(r => r.data),

  get: (id: number) =>
    client.get<Patient>(`/patients/${id}`).then(r => r.data),

  create: (data: Partial<Patient>) =>
    client.post<Patient>('/patients', data).then(r => r.data),

  update: (id: number, data: Partial<Patient>) =>
    client.put<Patient>(`/patients/${id}`, data).then(r => r.data),

  highRisk: () =>
    client.get<Patient[]>('/patients/high-risk').then(r => r.data),
}
