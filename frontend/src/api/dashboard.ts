import client from './client'
import type { AshaDashboardStats, PhcDashboardStats } from '../types'

export const dashboardApi = {
  ashaStats: () =>
    client.get<AshaDashboardStats>('/dashboard/asha').then(r => r.data),

  phcStats: () =>
    client.get<PhcDashboardStats>('/dashboard/phc').then(r => r.data),

  patientStats: () =>
    client.get('/dashboard/patient').then(r => r.data),
}
