import React, { useContext } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider, AuthContext } from './contexts/AuthContext'
import { LanguageProvider } from './contexts/LanguageContext'

// Pages
import { LandingPage } from './pages/LandingPage'
import { LoginPage } from './pages/LoginPage'
import { TriagePage } from './pages/TriagePage'
import { TriageResultPage } from './pages/TriageResultPage'
import { EmergencyPage } from './pages/EmergencyPage'

// Patient
import { PatientDashboard } from './pages/patient/PatientDashboard'
import { PatientAppointments } from './pages/patient/PatientAppointments'
import { PatientFollowUps } from './pages/patient/PatientFollowUps'

// ASHA
import { AshaDashboard } from './pages/asha/AshaDashboard'
import { AshaPatients } from './pages/asha/AshaPatients'
import { AshaFollowUps } from './pages/asha/AshaFollowUps'
import { AshaConsultations } from './pages/asha/AshaConsultations'
import { AshaMedicineStock } from './pages/asha/AshaMedicineStock'

// PHC
import { PhcDashboard } from './pages/phc/PhcDashboard'
import { PhcPatients } from './pages/phc/PhcPatients'
import { PhcMedicineInventory } from './pages/phc/PhcMedicineInventory'
import { PhcReports } from './pages/phc/PhcReports'

import { PageSpinner } from './components/ui/Spinner'
import type { UserRole } from './types'

// ─── Protected Route ──────────────────────────────────────────────────────────
function ProtectedRoute({ children, roles }: { children: React.ReactNode; roles?: UserRole[] }) {
  const auth = useContext(AuthContext)

  if (auth?.isLoading) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <PageSpinner />
      </div>
    )
  }

  if (!auth?.isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (roles && auth.user && !roles.includes(auth.user.role)) {
    // Redirect to appropriate dashboard for user's role
    const roleRedirects: Record<UserRole, string> = {
      PATIENT: '/patient/dashboard',
      ASHA_WORKER: '/asha/dashboard',
      PHC_STAFF: '/phc/dashboard',
      ADMIN: '/phc/dashboard',
    }
    return <Navigate to={roleRedirects[auth.user.role]} replace />
  }

  return <>{children}</>
}

// ─── App Router ───────────────────────────────────────────────────────────────
function AppRoutes() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/triage" element={<TriagePage />} />
      <Route path="/triage/result" element={<TriageResultPage />} />
      <Route path="/emergency" element={<EmergencyPage />} />

      {/* Patient */}
      <Route path="/patient/dashboard" element={
        <ProtectedRoute roles={['PATIENT']}>
          <PatientDashboard />
        </ProtectedRoute>
      } />
      <Route path="/patient/appointments" element={
        <ProtectedRoute roles={['PATIENT']}>
          <PatientAppointments />
        </ProtectedRoute>
      } />
      <Route path="/patient/followups" element={
        <ProtectedRoute roles={['PATIENT']}>
          <PatientFollowUps />
        </ProtectedRoute>
      } />

      {/* ASHA */}
      <Route path="/asha/dashboard" element={
        <ProtectedRoute roles={['ASHA_WORKER']}>
          <AshaDashboard />
        </ProtectedRoute>
      } />
      <Route path="/asha/patients" element={
        <ProtectedRoute roles={['ASHA_WORKER']}>
          <AshaPatients />
        </ProtectedRoute>
      } />
      <Route path="/asha/followups" element={
        <ProtectedRoute roles={['ASHA_WORKER']}>
          <AshaFollowUps />
        </ProtectedRoute>
      } />
      <Route path="/asha/consultations" element={
        <ProtectedRoute roles={['ASHA_WORKER']}>
          <AshaConsultations />
        </ProtectedRoute>
      } />
      <Route path="/asha/medicine-stock" element={
        <ProtectedRoute roles={['ASHA_WORKER']}>
          <AshaMedicineStock />
        </ProtectedRoute>
      } />

      {/* PHC */}
      <Route path="/phc/dashboard" element={
        <ProtectedRoute roles={['PHC_STAFF', 'ADMIN']}>
          <PhcDashboard />
        </ProtectedRoute>
      } />
      <Route path="/phc/patients" element={
        <ProtectedRoute roles={['PHC_STAFF', 'ADMIN']}>
          <PhcPatients />
        </ProtectedRoute>
      } />
      <Route path="/phc/medicine-inventory" element={
        <ProtectedRoute roles={['PHC_STAFF', 'ADMIN']}>
          <PhcMedicineInventory />
        </ProtectedRoute>
      } />
      <Route path="/phc/reports" element={
        <ProtectedRoute roles={['PHC_STAFF', 'ADMIN']}>
          <PhcReports />
        </ProtectedRoute>
      } />

      {/* Catch-all */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

// ─── Root App ─────────────────────────────────────────────────────────────────
export default function App() {
  return (
    <BrowserRouter>
      <LanguageProvider>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </LanguageProvider>
    </BrowserRouter>
  )
}
