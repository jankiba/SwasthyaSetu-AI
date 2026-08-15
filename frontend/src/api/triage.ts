import client from './client'
import type { TriageRequest, TriageResponse } from '../types'

export const triageApi = {
  // POST /api/triage — runs the full AI orchestration pipeline
  analyze: (data: TriageRequest) =>
    client.post<TriageResponse>('/triage', data).then(r => r.data),

  list: (params?: { patient_id?: number; page?: number; size?: number }) =>
    client.get<TriageResponse[]>('/triage', { params }).then(r => r.data),

  get: (id: number) =>
    client.get<TriageResponse>(`/triage/${id}`).then(r => r.data),
}
