import React, { useContext, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Lock, Mail } from 'lucide-react'
import { theme } from '../theme'
import { AuthContext } from '../contexts/AuthContext'
import { LanguageContext } from '../contexts/LanguageContext'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { Alert } from '../components/ui/Alert'

const DEMO_ACCOUNTS = [
  { label: 'Patient', email: 'patient@demo.com', password: 'demo123', role: 'PATIENT' },
  { label: 'ASHA Worker', email: 'asha@demo.com', password: 'demo123', role: 'ASHA_WORKER' },
  { label: 'PHC Staff', email: 'phc@demo.com', password: 'demo123', role: 'PHC_STAFF' },
  { label: 'Admin', email: 'admin@demo.com', password: 'demo123', role: 'ADMIN' },
]

const ROLE_REDIRECTS: Record<string, string> = {
  PATIENT: '/patient/dashboard',
  ASHA_WORKER: '/asha/dashboard',
  PHC_STAFF: '/phc/dashboard',
  ADMIN: '/phc/dashboard',
}

export function LoginPage() {
  const auth = useContext(AuthContext)
  const lang = useContext(LanguageContext)
  const t = lang?.t ?? ((k: string) => k)
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!email || !password) return
    setError(null)
    setLoading(true)
    try {
      await auth!.login(email, password)
      const role = auth!.user?.role ?? 'PATIENT'
      navigate(ROLE_REDIRECTS[role] ?? '/')
    } catch {
      setError('Invalid email or password. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const quickLogin = async (demoEmail: string, demoPassword: string, role: string) => {
    setError(null)
    setLoading(true)
    try {
      await auth!.login(demoEmail, demoPassword)
      navigate(ROLE_REDIRECTS[role] ?? '/')
    } catch {
      setError('Demo login failed. Ensure backend is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: `linear-gradient(135deg, ${theme.colors.primaryLight} 0%, ${theme.colors.surfaceAlt} 100%)`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: theme.spacing.lg,
    }}>
      <div style={{ width: '100%', maxWidth: 440 }}>
        {/* Logo */}
        <div style={{ textAlign: 'center', marginBottom: theme.spacing.xl }}>
          <div style={{
            width: 64, height: 64, borderRadius: '50%',
            background: theme.colors.primary,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 12px',
          }}>
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
              <rect x="13" y="4" width="6" height="24" rx="3" fill="white" />
              <rect x="4" y="13" width="24" height="6" rx="3" fill="white" />
              <circle cx="16" cy="16" r="4" fill={theme.colors.primary} />
            </svg>
          </div>
          <h1 style={{ fontSize: theme.font.sizes.xl, fontWeight: 800, color: theme.colors.primary, margin: 0 }}>
            SwasthyaSetu AI
          </h1>
        </div>

        {/* Main card */}
        <div style={{
          background: theme.colors.surface,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadow.lg,
          padding: theme.spacing.xl,
          marginBottom: theme.spacing.lg,
        }}>
          <h2 style={{ fontSize: theme.font.sizes.xl, fontWeight: 800, color: theme.colors.text, marginBottom: 4 }}>
            {t('login.title')}
          </h2>
          <p style={{ color: theme.colors.textMuted, fontSize: theme.font.sizes.sm, marginBottom: theme.spacing.lg }}>
            {t('login.subtitle')}
          </p>

          {error && <Alert variant="error" style={{ marginBottom: theme.spacing.md }}>{error}</Alert>}

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.md }}>
            <Input
              label={t('login.email')}
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="you@example.com"
              leftIcon={<Mail size={16} />}
              required
              autoComplete="email"
            />
            <Input
              label={t('login.password')}
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              leftIcon={<Lock size={16} />}
              required
              autoComplete="current-password"
            />
            <Button type="submit" loading={loading} fullWidth style={{ marginTop: 4 }}>
              {t('login.submit')}
            </Button>
          </form>
        </div>

        {/* Demo accounts */}
        <div style={{
          background: theme.colors.surface,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadow.sm,
          padding: theme.spacing.lg,
          border: `1px solid ${theme.colors.border}`,
        }}>
          <h3 style={{
            fontSize: theme.font.sizes.sm, fontWeight: 700, color: theme.colors.textMuted,
            textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: theme.spacing.md,
          }}>
            {t('login.demo')}
          </h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
            {DEMO_ACCOUNTS.map(acc => (
              <button
                key={acc.role}
                onClick={() => quickLogin(acc.email, acc.password, acc.role)}
                disabled={loading}
                style={{
                  padding: '10px 12px',
                  borderRadius: theme.radius.md,
                  border: `1px solid ${theme.colors.border}`,
                  background: theme.colors.surfaceAlt,
                  cursor: loading ? 'not-allowed' : 'pointer',
                  textAlign: 'left',
                  opacity: loading ? 0.6 : 1,
                }}
              >
                <p style={{ margin: '0 0 2px', fontWeight: 700, fontSize: theme.font.sizes.sm, color: theme.colors.text }}>
                  {acc.label}
                </p>
                <p style={{ margin: 0, fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>
                  {acc.email}
                </p>
                <span style={{
                  display: 'inline-block', marginTop: 4,
                  padding: '1px 8px', borderRadius: theme.radius.full,
                  background: theme.colors.primaryLight,
                  color: theme.colors.primary, fontSize: '10px', fontWeight: 700,
                }}>
                  {t('login.quick_login')}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
