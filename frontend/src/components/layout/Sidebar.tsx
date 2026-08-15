import React, { useContext } from 'react'
import { NavLink } from 'react-router-dom'
import {
  Activity, AlertTriangle, BarChart2, Calendar, ClipboardList,
  Home, Package, Pill, UserCheck, Users, type LucideIcon
} from 'lucide-react'
import { theme } from '../../theme'
import { AuthContext } from '../../contexts/AuthContext'

interface NavItem {
  icon: LucideIcon
  label: string
  to: string
}

const ashaLinks: NavItem[] = [
  { icon: Home, label: 'Dashboard', to: '/asha/dashboard' },
  { icon: Users, label: 'Patients', to: '/asha/patients' },
  { icon: AlertTriangle, label: 'High Risk', to: '/asha/patients?filter=high_risk' },
  { icon: Calendar, label: 'Follow-ups', to: '/asha/followups' },
  { icon: UserCheck, label: 'Consultations', to: '/asha/consultations' },
  { icon: Pill, label: 'Medicine Stock', to: '/asha/medicine-stock' },
]

const phcLinks: NavItem[] = [
  { icon: Home, label: 'Dashboard', to: '/phc/dashboard' },
  { icon: Users, label: 'Patients', to: '/phc/patients' },
  { icon: Package, label: 'Medicine Inventory', to: '/phc/medicine-inventory' },
  { icon: BarChart2, label: 'Reports', to: '/phc/reports' },
  { icon: UserCheck, label: 'Consultations', to: '/asha/consultations' },
]

const patientLinks: NavItem[] = [
  { icon: Activity, label: 'Dashboard', to: '/patient/dashboard' },
  { icon: Calendar, label: 'Appointments', to: '/patient/appointments' },
  { icon: ClipboardList, label: 'Follow-ups', to: '/patient/followups' },
]

interface SidebarProps {
  open?: boolean
  onClose?: () => void
}

export function Sidebar({ open = true, onClose }: SidebarProps) {
  const auth = useContext(AuthContext)

  const links = auth?.isAshaWorker()
    ? ashaLinks
    : auth?.isPhcStaff() || auth?.isAdmin()
      ? phcLinks
      : patientLinks

  const roleBadge = auth?.isAshaWorker()
    ? 'ASHA Worker'
    : auth?.isPhcStaff()
      ? 'PHC Staff'
      : auth?.isAdmin()
        ? 'Admin'
        : 'Patient'

  return (
    <>
      {/* Overlay for mobile */}
      {!open && (
        <div
          onClick={onClose}
          style={{
            display: 'none',
            position: 'fixed', inset: 0, zIndex: 98,
            background: 'rgba(0,0,0,0.4)',
          }}
        />
      )}

      <aside style={{
        width: 240,
        minHeight: '100%',
        background: theme.colors.surface,
        borderRight: `1px solid ${theme.colors.border}`,
        display: 'flex',
        flexDirection: 'column',
        flexShrink: 0,
        transition: 'transform 0.25s',
      }}>
        <nav style={{ flex: 1, padding: `${theme.spacing.md} ${theme.spacing.sm}` }}>
          {links.map(({ icon: Icon, label, to }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              style={({ isActive }) => ({
                display: 'flex',
                alignItems: 'center',
                gap: theme.spacing.sm,
                padding: '10px 14px',
                borderRadius: theme.radius.md,
                textDecoration: 'none',
                fontSize: theme.font.sizes.md,
                fontWeight: isActive ? 700 : 500,
                color: isActive ? theme.colors.primary : theme.colors.textMuted,
                background: isActive ? theme.colors.primaryLight : 'transparent',
                marginBottom: 2,
                transition: 'background 0.15s, color 0.15s',
              })}
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Role badge at bottom */}
        <div style={{
          padding: theme.spacing.md,
          borderTop: `1px solid ${theme.colors.border}`,
        }}>
          <span style={{
            display: 'inline-flex', alignItems: 'center', gap: 6,
            padding: '4px 12px',
            background: theme.colors.secondaryLight,
            color: theme.colors.secondary,
            borderRadius: theme.radius.full,
            fontSize: theme.font.sizes.xs,
            fontWeight: 700,
          }}>
            {roleBadge}
          </span>
          {auth?.user?.village && (
            <p style={{ fontSize: theme.font.sizes.xs, color: theme.colors.textMuted, margin: '6px 0 0' }}>
              📍 {auth.user.village}
            </p>
          )}
        </div>
      </aside>
    </>
  )
}
