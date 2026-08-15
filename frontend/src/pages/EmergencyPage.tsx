import React, { useContext } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { AlertTriangle, ArrowLeft, Phone } from 'lucide-react'
import { theme } from '../theme'
import { LanguageContext } from '../contexts/LanguageContext'
import { Alert } from '../components/ui/Alert'
import type { TriageResponse } from '../types'

export function EmergencyPage() {
  const lang = useContext(LanguageContext)
  const t = lang?.t ?? ((k: string) => k)
  const location = useLocation()
  const navigate = useNavigate()
  const result = location.state?.result as TriageResponse | undefined

  return (
    <div style={{
      minHeight: '100vh',
      background: theme.colors.dangerLight,
      fontFamily: theme.font.family,
    }}>
      {/* Top bar */}
      <div style={{
        background: theme.colors.danger,
        padding: `${theme.spacing.md} ${theme.spacing.lg}`,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
      }}>
        <button
          onClick={() => navigate(-1)}
          style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'white', display: 'flex', alignItems: 'center', gap: 6 }}
        >
          <ArrowLeft size={20} />
          <span style={{ fontWeight: 600, fontSize: theme.font.sizes.sm }}>{t('emergency.back')}</span>
        </button>
        <span style={{ color: 'white', fontWeight: 700, fontSize: theme.font.sizes.md }}>SwasthyaSetu AI</span>
        <div style={{ width: 60 }} />
      </div>

      <div style={{ maxWidth: 600, margin: '0 auto', padding: `${theme.spacing.xl} ${theme.spacing.lg}` }}>
        {/* Emergency heading */}
        <div style={{ textAlign: 'center', marginBottom: theme.spacing.xl }}>
          <div style={{
            width: 80, height: 80,
            borderRadius: '50%',
            background: theme.colors.danger,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 20px',
            animation: 'pulse 1.5s cubic-bezier(0.4, 0, 0.6, 1) infinite',
          }}>
            <AlertTriangle size={40} color="white" />
          </div>
          <h1 style={{
            fontSize: theme.font.sizes.xxl,
            fontWeight: 900,
            color: theme.colors.danger,
            margin: '0 0 12px',
            lineHeight: 1.2,
          }}>
            {t('emergency.title')}
          </h1>
          <p style={{ fontSize: theme.font.sizes.lg, color: theme.colors.text, margin: 0, fontWeight: 600 }}>
            {t('emergency.subtitle')}
          </p>
        </div>

        {/* Guidance */}
        <div style={{
          background: theme.colors.surface,
          border: `2px solid ${theme.colors.danger}`,
          borderRadius: theme.radius.xl,
          padding: theme.spacing.xl,
          marginBottom: theme.spacing.lg,
          textAlign: 'center',
        }}>
          <p style={{ fontSize: theme.font.sizes.lg, fontWeight: 700, color: theme.colors.text, margin: '0 0 20px', lineHeight: 1.5 }}>
            {t('emergency.guidance')}
          </p>

          {/* Emergency number */}
          <div style={{
            background: theme.colors.danger,
            color: 'white',
            borderRadius: theme.radius.lg,
            padding: '16px 24px',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12,
          }}>
            <Phone size={28} fill="white" />
            <div style={{ textAlign: 'left' }}>
              <p style={{ margin: 0, fontSize: theme.font.sizes.xxl, fontWeight: 900, letterSpacing: '2px' }}>108</p>
              <p style={{ margin: 0, fontSize: theme.font.sizes.sm, opacity: 0.9 }}>Emergency Ambulance (Free)</p>
            </div>
          </div>
        </div>

        {/* Detected symptoms */}
        {result?.extracted_symptoms && result.extracted_symptoms.length > 0 && (
          <div style={{
            background: theme.colors.surface,
            border: `1px solid ${theme.colors.border}`,
            borderRadius: theme.radius.lg,
            padding: theme.spacing.lg,
            marginBottom: theme.spacing.lg,
          }}>
            <h3 style={{ fontSize: theme.font.sizes.md, fontWeight: 700, color: theme.colors.text, margin: '0 0 12px' }}>
              {t('emergency.symptoms_detected')}
            </h3>
            <ul style={{ margin: 0, paddingLeft: 20, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {result.extracted_symptoms.map((s, i) => (
                <li key={i} style={{ fontSize: theme.font.sizes.md, color: theme.colors.text }}>{s}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Disclaimer */}
        <Alert variant="warning">{t('emergency.disclaimer')}</Alert>
      </div>

      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.85; transform: scale(1.05); }
        }
      `}</style>
    </div>
  )
}
