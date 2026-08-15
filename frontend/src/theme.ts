export const theme = {
  colors: {
    primary: '#1B6CA8',
    primaryLight: '#E8F4FD',
    secondary: '#2E8B57',
    secondaryLight: '#E8F5E9',
    accent: '#F59E0B',
    danger: '#DC2626',
    dangerLight: '#FEF2F2',
    warning: '#F97316',
    warningLight: '#FFF7ED',
    success: '#16A34A',
    successLight: '#F0FDF4',
    surface: '#FFFFFF',
    surfaceAlt: '#F8FAFC',
    border: '#E2E8F0',
    text: '#1E293B',
    textMuted: '#64748B',
    textLight: '#94A3B8',
    white: '#FFFFFF',
  },
  severity: {
    GREEN: { bg: '#F0FDF4', text: '#15803D', border: '#86EFAC', badge: '#16A34A' },
    YELLOW: { bg: '#FEFCE8', text: '#A16207', border: '#FDE047', badge: '#CA8A04' },
    ORANGE: { bg: '#FFF7ED', text: '#C2410C', border: '#FB923C', badge: '#EA580C' },
    RED: { bg: '#FEF2F2', text: '#991B1B', border: '#FCA5A5', badge: '#DC2626' },
  },
  spacing: { xs: '4px', sm: '8px', md: '16px', lg: '24px', xl: '32px', xxl: '48px' },
  radius: { sm: '6px', md: '8px', lg: '12px', xl: '16px', full: '9999px' },
  shadow: {
    sm: '0 1px 3px rgba(0,0,0,0.08)',
    md: '0 4px 12px rgba(0,0,0,0.08)',
    lg: '0 8px 24px rgba(0,0,0,0.10)',
  },
  font: {
    family: '-apple-system, "Segoe UI", system-ui, "Noto Sans Gujarati", sans-serif',
    sizes: {
      xs: '12px',
      sm: '13px',
      md: '15px',
      lg: '18px',
      xl: '24px',
      xxl: '32px',
      hero: '48px',
    },
  },
} as const

export type SeverityLevel = keyof typeof theme.severity
