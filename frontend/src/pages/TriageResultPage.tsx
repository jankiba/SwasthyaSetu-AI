import React, { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { theme } from '../theme'
import { TriageResult } from '../components/triage/TriageResult'
import { SimpleLayout } from '../components/layout/PageLayout'
import type { TriageResponse } from '../types'

export function TriageResultPage() {
  const location = useLocation()
  const navigate = useNavigate()
  const result = location.state?.result as TriageResponse | undefined

  // If RED: redirect to emergency immediately
  useEffect(() => {
    if (result?.severity === 'RED') {
      navigate('/emergency', { state: { result }, replace: true })
    }
  }, [result, navigate])

  if (!result) {
    return (
      <SimpleLayout>
        <div style={{ maxWidth: 680, margin: '0 auto', padding: theme.spacing.xl, textAlign: 'center' }}>
          <p style={{ color: theme.colors.textMuted }}>No result available. Please start a new health check.</p>
          <button
            onClick={() => navigate('/triage')}
            style={{
              marginTop: 16, padding: '10px 24px', background: theme.colors.primary,
              color: 'white', border: 'none', borderRadius: theme.radius.md,
              cursor: 'pointer', fontWeight: 700,
            }}
          >
            Start Health Check
          </button>
        </div>
      </SimpleLayout>
    )
  }

  if (result.severity === 'RED') return null // will redirect

  return (
    <SimpleLayout>
      <div style={{ padding: `${theme.spacing.xl} ${theme.spacing.lg}` }}>
        <TriageResult result={result} />
      </div>
    </SimpleLayout>
  )
}
