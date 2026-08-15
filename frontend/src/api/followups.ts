import client from './client'
import type { FollowUp } from '../types'

export const followupsApi = {
  list: (params?: { status?: string; page?: number; size?: number }) =>
    client.get<FollowUp[]>('/followups', { params }).then(r => r.data),

  get: (id: number) =>
    client.get<FollowUp>(`/followups/${id}`).then(r => r.data),

  markComplete: (id: number, notes?: string) =>
    client.patch<FollowUp>(`/followups/${id}/complete`, { notes }).then(r => r.data),

  create: (data: Partial<FollowUp>) =>
    client.post<FollowUp>('/followups', data).then(r => r.data),
}
