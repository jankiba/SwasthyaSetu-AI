// ─── Auth & User ─────────────────────────────────────────────────────────────

export type UserRole = 'PATIENT' | 'ASHA_WORKER' | 'PHC_STAFF' | 'ADMIN'

export interface User {
  id: number
  email: string
  full_name: string
  phone?: string
  role: UserRole
  village?: string
  profile_photo?: string
}

export interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user_id: number
  email: string
  full_name: string
  role: UserRole
}

// ─── Triage ──────────────────────────────────────────────────────────────────

export type SeverityLevel = 'GREEN' | 'YELLOW' | 'ORANGE' | 'RED'

export interface TriageRequest {
  raw_input: string
  input_language?: 'en' | 'gu'
  patient_id?: number
}

export interface TriageResponse {
  id: number
  severity: SeverityLevel
  severity_score: number
  extracted_symptoms: string[]
  duration_description?: string
  reasoning_summary?: string
  recommended_action?: string
  requires_doctor: boolean
  requires_emergency: boolean
  ai_explanation?: string
  created_at: string
  patient_id: number | null
  raw_input: string
  input_language: string
}

// ─── Patient ─────────────────────────────────────────────────────────────────

export interface Patient {
  id: number
  full_name: string
  age: number
  gender: 'MALE' | 'FEMALE' | 'OTHER'
  village: string
  phone: string
  blood_group?: string
  last_triage?: TriageResponse
  last_triage_date?: string
  risk_level?: SeverityLevel
  asha_worker_id?: number
  created_at: string
}

// ─── Appointments ─────────────────────────────────────────────────────────────

export type AppointmentStatus = 'SCHEDULED' | 'COMPLETED' | 'CANCELLED' | 'NO_SHOW'

export interface Appointment {
  id: number
  patient_id: number
  patient_name: string
  doctor_id: number
  doctor_name: string
  scheduled_at: string
  status: AppointmentStatus
  reason?: string
  notes?: string
  triage_id?: number
}

export interface Doctor {
  id: number
  full_name: string
  specialization: string
  available_slots: TimeSlot[]
}

export interface TimeSlot {
  id: string
  datetime: string
  available: boolean
}

// ─── Follow-ups ───────────────────────────────────────────────────────────────

export type FollowUpStatus = 'PENDING' | 'COMPLETED' | 'MISSED' | 'RESCHEDULED'

export interface FollowUp {
  id: number
  patient_id: number
  patient_name: string
  patient_village: string
  asha_worker_id: number
  due_date: string
  status: FollowUpStatus
  notes?: string
  triage_id?: number
  severity?: SeverityLevel
}

// ─── Medicine ─────────────────────────────────────────────────────────────────

export type MedicineStatus = 'IN_STOCK' | 'LOW_STOCK' | 'OUT_OF_STOCK'

export interface Medicine {
  id: number
  name: string
  generic_name?: string
  category: string
  available_qty: number
  min_threshold: number
  unit: string
  expiry_date?: string
  status: MedicineStatus
  last_updated: string
}

// ─── Dashboard Stats ─────────────────────────────────────────────────────────

export interface AshaDashboardStats {
  total_patients: number
  high_risk_cases: number
  todays_followups: number
  pending_consultations: number
  low_stock_medicines: number
  recent_triage: TriageResponse[]
  high_priority_patients: Patient[]
  upcoming_followups: FollowUp[]
  medicine_alerts: Medicine[]
}

export interface PhcDashboardStats {
  patients_today: number
  emergency_referrals: number
  pending_teleconsultations: number
  low_stock_medicines: number
  severity_distribution: Record<SeverityLevel, number>
  weekly_activity: WeeklyActivity[]
  medicine_stock: Medicine[]
  asha_activity: AshaActivity[]
}

export interface WeeklyActivity {
  date: string
  triage_sessions: number
  consultations: number
}

export interface AshaActivity {
  asha_name: string
  patients_visited: number
  triage_sessions: number
  followups_completed: number
}

// ─── Notifications ────────────────────────────────────────────────────────────

export interface Notification {
  id: number
  title: string
  message: string
  type: 'INFO' | 'WARNING' | 'DANGER' | 'SUCCESS'
  read: boolean
  created_at: string
}

// ─── API Generic ──────────────────────────────────────────────────────────────

export interface ApiError {
  detail: string
  status?: number
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
}
