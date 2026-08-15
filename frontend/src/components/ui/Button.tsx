import React from 'react'
import { theme } from '../../theme'

type Variant = 'primary' | 'secondary' | 'danger' | 'ghost' | 'outline'
type Size = 'sm' | 'md' | 'lg'

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  size?: Size
  loading?: boolean
  fullWidth?: boolean
  children: React.ReactNode
}

const variantStyles: Record<Variant, React.CSSProperties> = {
  primary: {
    background: theme.colors.primary,
    color: theme.colors.white,
    border: `1px solid ${theme.colors.primary}`,
  },
  secondary: {
    background: theme.colors.secondary,
    color: theme.colors.white,
    border: `1px solid ${theme.colors.secondary}`,
  },
  danger: {
    background: theme.colors.danger,
    color: theme.colors.white,
    border: `1px solid ${theme.colors.danger}`,
  },
  ghost: {
    background: 'transparent',
    color: theme.colors.primary,
    border: '1px solid transparent',
  },
  outline: {
    background: 'transparent',
    color: theme.colors.primary,
    border: `1px solid ${theme.colors.primary}`,
  },
}

const sizeStyles: Record<Size, React.CSSProperties> = {
  sm: { padding: '6px 12px', fontSize: theme.font.sizes.sm, borderRadius: theme.radius.sm },
  md: { padding: '10px 20px', fontSize: theme.font.sizes.md, borderRadius: theme.radius.md },
  lg: { padding: '14px 28px', fontSize: theme.font.sizes.lg, borderRadius: theme.radius.md },
}

export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  fullWidth = false,
  children,
  disabled,
  style,
  ...props
}: ButtonProps) {
  const isDisabled = disabled || loading

  return (
    <button
      {...props}
      disabled={isDisabled}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: theme.spacing.sm,
        fontFamily: theme.font.family,
        fontWeight: 600,
        cursor: isDisabled ? 'not-allowed' : 'pointer',
        transition: 'opacity 0.15s, transform 0.1s',
        width: fullWidth ? '100%' : undefined,
        opacity: isDisabled ? 0.6 : 1,
        ...variantStyles[variant],
        ...sizeStyles[size],
        ...style,
      }}
    >
      {loading ? (
        <>
          <span style={{
            width: 14, height: 14, border: '2px solid currentColor',
            borderTopColor: 'transparent', borderRadius: '50%',
            display: 'inline-block',
            animation: 'spin 0.7s linear infinite',
          }} />
          {children}
        </>
      ) : children}
    </button>
  )
}
