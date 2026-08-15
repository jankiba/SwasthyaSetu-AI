import React, { useContext, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Bell, LogOut, Menu, X } from 'lucide-react'
import { theme } from '../../theme'
import { AuthContext } from '../../contexts/AuthContext'
import { LanguageContext } from '../../contexts/LanguageContext'
import { useNotifications } from '../../hooks/useNotifications'

export function Navbar({ onMenuClick }: { onMenuClick?: () => void }) {
  const auth = useContext(AuthContext)
  const lang = useContext(LanguageContext)
  const { unreadCount } = useNotifications()
  const navigate = useNavigate()
  const [showNotifDropdown, setShowNotifDropdown] = useState(false)
  const { notifications, markAllRead } = useNotifications()

  const handleLogout = () => {
    auth?.logout()
    navigate('/login')
  }

  return (
    <nav style={{
      position: 'sticky', top: 0, zIndex: 100,
      background: theme.colors.surface,
      borderBottom: `1px solid ${theme.colors.border}`,
      boxShadow: theme.shadow.sm,
      height: 60,
      display: 'flex', alignItems: 'center',
      padding: `0 ${theme.spacing.lg}`,
      gap: theme.spacing.md,
    }}>
      {/* Hamburger for mobile */}
      {onMenuClick && (
        <button
          onClick={onMenuClick}
          style={{ background: 'none', border: 'none', cursor: 'pointer', display: 'flex', color: theme.colors.text }}
        >
          <Menu size={22} />
        </button>
      )}

      {/* Logo */}
      <Link to="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: theme.spacing.sm }}>
        <svg width="30" height="30" viewBox="0 0 30 30" fill="none">
          <circle cx="15" cy="15" r="15" fill={theme.colors.primaryLight} />
          {/* Medical cross */}
          <rect x="12" y="7" width="6" height="16" rx="2" fill={theme.colors.primary} />
          <rect x="7" y="12" width="16" height="6" rx="2" fill={theme.colors.primary} />
          {/* Snake coil hint */}
          <circle cx="15" cy="15" r="3" fill={theme.colors.surface} />
        </svg>
        <span style={{
          fontWeight: 800,
          fontSize: theme.font.sizes.lg,
          color: theme.colors.primary,
          fontFamily: theme.font.family,
          letterSpacing: '-0.3px',
        }}>
          {lang?.t('nav.brand') ?? 'SwasthyaSetu AI'}
        </span>
      </Link>

      <div style={{ flex: 1 }} />

      {/* Language toggle */}
      <div style={{ display: 'flex', gap: 2 }}>
        {(['en', 'gu'] as const).map(code => (
          <button
            key={code}
            onClick={() => lang?.setLanguage(code)}
            style={{
              padding: '4px 10px',
              fontSize: theme.font.sizes.sm,
              fontWeight: 600,
              border: `1px solid ${lang?.language === code ? theme.colors.primary : theme.colors.border}`,
              background: lang?.language === code ? theme.colors.primaryLight : 'transparent',
              color: lang?.language === code ? theme.colors.primary : theme.colors.textMuted,
              borderRadius: theme.radius.sm,
              cursor: 'pointer',
            }}
          >
            {code === 'en' ? 'EN' : 'ગુ'}
          </button>
        ))}
      </div>

      {/* Notifications */}
      {auth?.isAuthenticated && (
        <div style={{ position: 'relative' }}>
          <button
            onClick={() => setShowNotifDropdown(p => !p)}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              color: theme.colors.textMuted, position: 'relative', display: 'flex', padding: 6,
            }}
          >
            <Bell size={20} />
            {unreadCount > 0 && (
              <span style={{
                position: 'absolute', top: 0, right: 0,
                background: theme.colors.danger, color: '#fff',
                borderRadius: '50%', width: 16, height: 16,
                fontSize: '10px', fontWeight: 700,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}>
                {unreadCount > 9 ? '9+' : unreadCount}
              </span>
            )}
          </button>

          {showNotifDropdown && (
            <div style={{
              position: 'absolute', right: 0, top: '110%',
              background: theme.colors.surface, border: `1px solid ${theme.colors.border}`,
              borderRadius: theme.radius.lg, boxShadow: theme.shadow.lg,
              width: 320, maxHeight: 400, overflowY: 'auto', zIndex: 200,
            }}>
              <div style={{
                padding: `${theme.spacing.sm} ${theme.spacing.md}`,
                borderBottom: `1px solid ${theme.colors.border}`,
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
              }}>
                <span style={{ fontWeight: 700, fontSize: theme.font.sizes.md }}>Notifications</span>
                <button
                  onClick={() => { markAllRead(); setShowNotifDropdown(false) }}
                  style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: theme.font.sizes.xs, color: theme.colors.primary }}
                >
                  Mark all read
                </button>
              </div>
              {notifications.length === 0 ? (
                <p style={{ padding: theme.spacing.lg, textAlign: 'center', color: theme.colors.textMuted, fontSize: theme.font.sizes.sm }}>
                  No notifications
                </p>
              ) : notifications.slice(0, 10).map(n => (
                <div key={n.id} style={{
                  padding: theme.spacing.md,
                  borderBottom: `1px solid ${theme.colors.border}`,
                  background: n.read ? 'transparent' : theme.colors.primaryLight,
                }}>
                  <p style={{ fontWeight: 600, fontSize: theme.font.sizes.sm, margin: '0 0 2px', color: theme.colors.text }}>{n.title}</p>
                  <p style={{ fontSize: theme.font.sizes.xs, color: theme.colors.textMuted, margin: 0 }}>{n.message}</p>
                </div>
              ))}
              <button
                onClick={() => setShowNotifDropdown(false)}
                style={{
                  position: 'absolute', top: 8, right: 8,
                  background: 'none', border: 'none', cursor: 'pointer',
                  color: theme.colors.textMuted, display: 'flex',
                }}
              >
                <X size={16} />
              </button>
            </div>
          )}
        </div>
      )}

      {/* User */}
      {auth?.isAuthenticated && auth.user && (
        <div style={{ display: 'flex', alignItems: 'center', gap: theme.spacing.sm }}>
          <div style={{
            width: 34, height: 34, borderRadius: '50%',
            background: theme.colors.primaryLight,
            color: theme.colors.primary,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontWeight: 700, fontSize: theme.font.sizes.sm,
          }}>
            {auth.user.full_name.charAt(0).toUpperCase()}
          </div>
          <span style={{ fontSize: theme.font.sizes.sm, fontWeight: 600, color: theme.colors.text }}>
            {auth.user.full_name.split(' ')[0]}
          </span>
          <button
            onClick={handleLogout}
            title={lang?.t('nav.logout')}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              color: theme.colors.textMuted, display: 'flex', padding: 4,
            }}
          >
            <LogOut size={18} />
          </button>
        </div>
      )}
    </nav>
  )
}
