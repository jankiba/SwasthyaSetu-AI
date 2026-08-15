import React, { useContext } from 'react'
import { useNavigate } from 'react-router-dom'
import { Activity, Bell, Heart, Mic, Stethoscope } from 'lucide-react'
import { theme } from '../theme'
import { LanguageContext } from '../contexts/LanguageContext'
import { Button } from '../components/ui/Button'

const features = [
  { icon: Mic, key: 'voice' as const },
  { icon: Stethoscope, key: 'consult' as const },
  { icon: Heart, key: 'support' as const },
  { icon: Bell, key: 'followup' as const },
]

export function LandingPage() {
  const lang = useContext(LanguageContext)
  const t = lang?.t ?? ((k: string) => k)
  const navigate = useNavigate()

  return (
    <div style={{ fontFamily: theme.font.family }}>
      {/* Hero */}
      <section style={{
        background: `linear-gradient(135deg, ${theme.colors.primary} 0%, #0E4D80 100%)`,
        color: theme.colors.white,
        padding: `${theme.spacing.xxl} ${theme.spacing.xl}`,
        textAlign: 'center',
        minHeight: '60vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: theme.spacing.lg,
      }}>
        {/* Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: theme.spacing.md, marginBottom: theme.spacing.sm }}>
          <svg width="56" height="56" viewBox="0 0 56 56" fill="none">
            <circle cx="28" cy="28" r="28" fill="rgba(255,255,255,0.15)" />
            <rect x="23" y="12" width="10" height="32" rx="4" fill="white" />
            <rect x="12" y="23" width="32" height="10" rx="4" fill="white" />
            <circle cx="28" cy="28" r="5" fill={theme.colors.primary} />
          </svg>
          <h1 style={{ fontSize: theme.font.sizes.hero, fontWeight: 900, margin: 0, letterSpacing: '-1px' }}>
            {t('landing.hero_title')}
          </h1>
        </div>

        <p style={{
          fontSize: theme.font.sizes.lg,
          maxWidth: 580,
          opacity: 0.9,
          lineHeight: 1.7,
          margin: 0,
        }}>
          {t('landing.hero_subtitle')}
        </p>

        {/* Language selector */}
        <div style={{ display: 'flex', gap: 8 }}>
          {(['en', 'gu'] as const).map(code => (
            <button
              key={code}
              onClick={() => lang?.setLanguage(code)}
              style={{
                padding: '8px 20px',
                borderRadius: theme.radius.full,
                border: `2px solid ${lang?.language === code ? 'white' : 'rgba(255,255,255,0.4)'}`,
                background: lang?.language === code ? 'white' : 'transparent',
                color: lang?.language === code ? theme.colors.primary : 'white',
                fontWeight: 700,
                fontSize: theme.font.sizes.md,
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              {code === 'en' ? 'English' : 'ગુજરાતી'}
            </button>
          ))}
        </div>

        {/* CTAs */}
        <div style={{ display: 'flex', gap: theme.spacing.md, flexWrap: 'wrap', justifyContent: 'center', marginTop: theme.spacing.sm }}>
          <button
            onClick={() => navigate('/triage')}
            style={{
              padding: '16px 36px',
              background: 'white',
              color: theme.colors.primary,
              border: 'none',
              borderRadius: theme.radius.lg,
              fontSize: theme.font.sizes.lg,
              fontWeight: 800,
              cursor: 'pointer',
              boxShadow: theme.shadow.lg,
              display: 'flex', alignItems: 'center', gap: 10,
            }}
          >
            <Activity size={22} />
            {t('landing.start_check')}
          </button>
          <button
            onClick={() => navigate('/triage?mode=voice')}
            style={{
              padding: '16px 36px',
              background: 'transparent',
              color: 'white',
              border: '2px solid white',
              borderRadius: theme.radius.lg,
              fontSize: theme.font.sizes.lg,
              fontWeight: 800,
              cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: 10,
            }}
          >
            <Mic size={22} />
            {t('landing.speak_symptoms')}
          </button>
        </div>

        {/* IBM Granite badge */}
        <div style={{
          marginTop: theme.spacing.sm,
          padding: '6px 16px',
          background: 'rgba(255,255,255,0.12)',
          borderRadius: theme.radius.full,
          fontSize: theme.font.sizes.xs,
          opacity: 0.8,
        }}>
          Powered by IBM Granite AI
        </div>
      </section>

      {/* Feature Cards */}
      <section style={{
        padding: `${theme.spacing.xxl} ${theme.spacing.xl}`,
        maxWidth: 1100, margin: '0 auto',
      }}>
        <h2 style={{ textAlign: 'center', fontSize: theme.font.sizes.xxl, fontWeight: 800, color: theme.colors.text, marginBottom: theme.spacing.xl }}>
          How It Works
        </h2>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
          gap: theme.spacing.lg,
        }}>
          {features.map(({ icon: Icon, key }) => (
            <div
              key={key}
              style={{
                background: theme.colors.surface,
                border: `1px solid ${theme.colors.border}`,
                borderRadius: theme.radius.xl,
                padding: theme.spacing.xl,
                textAlign: 'center',
                boxShadow: theme.shadow.sm,
              }}
            >
              <div style={{
                width: 56, height: 56, borderRadius: '50%',
                background: theme.colors.primaryLight,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                margin: '0 auto 16px',
              }}>
                <Icon size={26} color={theme.colors.primary} />
              </div>
              <h3 style={{ fontSize: theme.font.sizes.lg, fontWeight: 700, color: theme.colors.text, marginBottom: 8 }}>
                {t(`landing.feature_${key}`)}
              </h3>
              <p style={{ fontSize: theme.font.sizes.sm, color: theme.colors.textMuted, lineHeight: 1.6, margin: 0 }}>
                {t(`landing.feature_${key}_desc`)}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Quick Login CTA */}
      <section style={{
        background: theme.colors.surfaceAlt,
        borderTop: `1px solid ${theme.colors.border}`,
        padding: `${theme.spacing.xl} ${theme.spacing.xl}`,
        textAlign: 'center',
        display: 'flex', flexDirection: 'column', alignItems: 'center', gap: theme.spacing.md,
      }}>
        <h2 style={{ fontSize: theme.font.sizes.xl, fontWeight: 800, color: theme.colors.text, margin: 0 }}>
          For Healthcare Workers
        </h2>
        <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.md, margin: 0 }}>
          ASHA workers and PHC staff can sign in to access patient management tools
        </p>
        <Button onClick={() => navigate('/login')}>Sign In</Button>
      </section>

      {/* Footer */}
      <footer style={{
        background: theme.colors.text,
        color: 'rgba(255,255,255,0.6)',
        textAlign: 'center',
        padding: `${theme.spacing.lg} ${theme.spacing.xl}`,
        fontSize: theme.font.sizes.xs,
      }}>
        {t('landing.footer')}
      </footer>
    </div>
  )
}
