import client from './client'
import type { Medicine } from '../types'

export const medicinesApi = {
  list: (params?: { status?: string; page?: number; size?: number }) =>
    client.get<Medicine[]>('/medicines', { params }).then(r => r.data),

  get: (id: number) =>
    client.get<Medicine>(`/medicines/${id}`).then(r => r.data),

  requestRestock: (id: number) =>
    client.post(`/medicines/${id}/restock`).then(r => r.data),

  update: (id: number, data: Partial<Medicine>) =>
    client.put<Medicine>(`/medicines/${id}`, data).then(r => r.data),
}
