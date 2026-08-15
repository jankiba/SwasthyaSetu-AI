import React from 'react'
import { theme } from '../../theme'

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  hint?: string
  leftIcon?: React.ReactNode
}

export function Input({ label, error, hint, leftIcon, style, id, ...props }: InputProps) {
  const inputId = id ?? label?.toLowerCase().replace(/\s+/g, '-')
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: theme.spacing.xs }}>
      {label && (
        <label
          htmlFor={inputId}
          style={{
            fontSize: theme.font.sizes.sm,
            fontWeight: 600,
            color: theme.colors.text,
          }}
        >
          {label}
        </label>
      )}
      <div style={{ position: 'relative' }}>
        {leftIcon && (
          <span style={{
            position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)',
            color: theme.colors.textMuted, display: 'flex',
          }}>
            {leftIcon}
          </span>
        )}
        <input
          id={inputId}
          {...props}
          style={{
            width: '100%',
            padding: leftIcon ? '10px 12px 10px 38px' : '10px 12px',
            fontSize: theme.font.sizes.md,
            fontFamily: theme.font.family,
            color: theme.colors.text,
            background: theme.colors.surface,
            border: `1px solid ${error ? theme.colors.danger : theme.colors.border}`,
            borderRadius: theme.radius.md,
            outline: 'none',
            transition: 'border-color 0.15s',
            boxSizing: 'border-box',
            ...style,
          }}
          onFocus={e => { e.currentTarget.style.borderColor = theme.colors.primary }}
          onBlur={e => { e.currentTarget.style.borderColor = error ? theme.colors.danger : theme.colors.border }}
        />
      </div>
      {error && (
        <span style={{ fontSize: theme.font.sizes.xs, color: theme.colors.danger }}>{error}</span>
      )}
      {hint && !error && (
        <span style={{ fontSize: theme.font.sizes.xs, color: theme.colors.textMuted }}>{hint}</span>
      )}
    </div>
  )
}
