import React, { useContext, useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { theme } from '../theme'
import { LanguageContext } from '../contexts/LanguageContext'
import { useTriage } from '../hooks/useTriage'
import { MicrophoneButton } from '../components/MicrophoneButton'
import { Button } from '../components/ui/Button'
import { Alert } from '../components/ui/Alert'
import { SimpleLayout } from '../components/layout/PageLayout'

const EXAMPLE_SYMPTOMS = [
  'Headache and fever for 2 days',
  'Cough, cold and body ache',
  'Chest pain and shortness of breath',
  'Stomach pain, vomiting and diarrhea',
]

const PROCESSING_STEPS = [
  'triage.processing.1',
  'triage.processing.2',
  'triage.processing.3',
  'triage.processing.4',
] as const

export function TriagePage() {
  const lang = useContext(LanguageContext)
  const t = lang?.t ?? ((k: string) => k)
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const isVoiceMode = searchParams.get('mode') === 'voice'

  const [symptoms, setSymptoms] = useState('')
  const { analyze, isLoading, error, processingStep } = useTriage()
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    if (!isVoiceMode) textareaRef.current?.focus()
  }, [isVoiceMode])

  const handleAnalyze = async () => {
    if (!symptoms.trim()) return
    const result = await analyze(symptoms.trim(), lang?.language === 'gu' ? 'gu' : 'en')
    if (result) {
      if (result.severity === 'RED') {
        navigate('/emergency', { state: { result } })
      } else {
        navigate('/triage/result', { state: { result } })
      }
    }
  }

  return (
    <SimpleLayout>
      <div style={{
        maxWidth: 680,
        margin: '0 auto',
        padding: `${theme.spacing.xxl} ${theme.spacing.lg}`,
        display: 'flex',
        flexDirection: 'column',
        gap: theme.spacing.xl,
      }}>
        {/* Header */}
        <div style={{ textAlign: 'center' }}>
          <h1 style={{ fontSize: theme.font.sizes.xxl, fontWeight: 900, color: theme.colors.primary, margin: '0 0 8px' }}>
            {t('triage.heading')}
          </h1>
          <span style={{
            fontSize: theme.font.sizes.xs, fontWeight: 600,
            padding: '3px 10px', borderRadius: theme.radius.full,
            background: theme.colors.primaryLight, color: theme.colors.primary,
          }}>
            {lang?.language === 'gu' ? 'ગુજરાતી' : 'English'}
          </span>
        </div>

        {/* Microphone */}
        <div style={{ display: 'flex', justifyContent: 'center' }}>
          <MicrophoneButton
            onTranscription={text => setSymptoms(prev => prev ? `${prev} ${text}` : text)}
            language={lang?.language === 'gu' ? 'gu-IN' : 'en-US'}
            disabled={isLoading}
          />
        </div>

        {/* Divider */}
        <div style={{ display: 'flex', alignItems: 'center', gap: theme.spacing.md }}>
          <hr style={{ flex: 1, border: 'none', borderTop: `1px solid ${theme.colors.border}` }} />
          <span style={{ fontSize: theme.font.sizes.sm, color: theme.colors.textMuted }}>{t('triage.or')}</span>
          <hr style={{ flex: 1, border: 'none', borderTop: `1px solid ${theme.colors.border}` }} />
        </div>

        {/* Textarea */}
        <div>
          <textarea
            ref={textareaRef}
            value={symptoms}
            onChange={e => setSymptoms(e.target.value)}
            placeholder={t('triage.placeholder')}
            disabled={isLoading}
            rows={5}
            style={{
              width: '100%',
              padding: theme.spacing.md,
              fontSize: theme.font.sizes.md,
              fontFamily: theme.font.family,
              color: theme.colors.text,
              background: theme.colors.surface,
              border: `1.5px solid ${theme.colors.border}`,
              borderRadius: theme.radius.lg,
              resize: 'vertical',
              outline: 'none',
              lineHeight: 1.7,
              boxSizing: 'border-box',
              transition: 'border-color 0.15s',
            }}
            onFocus={e => { e.currentTarget.style.borderColor = theme.colors.primary }}
            onBlur={e => { e.currentTarget.style.borderColor = theme.colors.border }}
          />

          {/* Example symptoms */}
          <div style={{ marginTop: theme.spacing.sm, display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            <span style={{ fontSize: theme.font.sizes.xs, color: theme.colors.textMuted, paddingTop: 4 }}>
              {t('triage.example_prefix')}
            </span>
            {EXAMPLE_SYMPTOMS.map(ex => (
              <button
                key={ex}
                onClick={() => setSymptoms(ex)}
                style={{
                  padding: '3px 10px',
                  borderRadius: theme.radius.full,
                  border: `1px solid ${theme.colors.border}`,
                  background: theme.colors.surfaceAlt,
                  fontSize: theme.font.sizes.xs,
                  color: theme.colors.primary,
                  cursor: 'pointer',
                  fontWeight: 500,
                }}
              >
                {ex}
              </button>
            ))}
          </div>
        </div>

        {/* Error */}
        {error && <Alert variant="error">{error}</Alert>}

        {/* Processing state */}
        {isLoading && (
          <div style={{
            background: theme.colors.primaryLight,
            border: `1px solid #93C5FD`,
            borderRadius: theme.radius.lg,
            padding: theme.spacing.lg,
          }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.sm }}>
              {PROCESSING_STEPS.map((step, i) => {
                const active = processingStep === i + 1
                const done = processingStep > i + 1
                return (
                  <div key={step} style={{ display: 'flex', alignItems: 'center', gap: theme.spacing.sm }}>
                    <div style={{
                      width: 20, height: 20, borderRadius: '50%',
                      background: done ? theme.colors.success : active ? theme.colors.primary : theme.colors.border,
                      display: 'flex', alignItems: 'center', justifyContent: 'center',
                      flexShrink: 0,
                      transition: 'background 0.3s',
                    }}>
                      {done && <span style={{ color: 'white', fontSize: 11, fontWeight: 700 }}>✓</span>}
                      {active && <div style={{
                        width: 8, height: 8, borderRadius: '50%',
                        border: '2px solid white', borderTopColor: 'transparent',
                        animation: 'spin 0.7s linear infinite',
                      }} />}
                    </div>
                    <span style={{
                      fontSize: theme.font.sizes.sm,
                      color: active ? theme.colors.primary : done ? theme.colors.success : theme.colors.textMuted,
                      fontWeight: active ? 700 : 400,
                    }}>
                      {t(step)}
                    </span>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Analyze button */}
        <Button
          fullWidth
          size="lg"
          onClick={handleAnalyze}
          loading={isLoading}
          disabled={!symptoms.trim() || isLoading}
        >
          {t('triage.analyze')}
        </Button>
      </div>
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </SimpleLayout>
  )
}
