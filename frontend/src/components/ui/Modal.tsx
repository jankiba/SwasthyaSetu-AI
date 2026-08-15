import React, { useEffect } from 'react'
import { X } from 'lucide-react'
import { theme } from '../../theme'

interface ModalProps {
  open: boolean
  onClose: () => void
  title?: string
  children: React.ReactNode
  maxWidth?: number
  footer?: React.ReactNode
}

export function Modal({ open, onClose, title, children, maxWidth = 560, footer }: ModalProps) {
  useEffect(() => {
    if (open) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => { document.body.style.overflow = '' }
  }, [open])

  if (!open) return null

  return (
    <div
      onClick={onClose}
      style={{
        position: 'fixed', inset: 0, zIndex: 1000,
        background: 'rgba(0,0,0,0.45)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        padding: theme.spacing.md,
      }}
    >
      <div
        onClick={e => e.stopPropagation()}
        style={{
          background: theme.colors.surface,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadow.lg,
          width: '100%',
          maxWidth,
          maxHeight: '90vh',
          overflowY: 'auto',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* Header */}
        <div style={{
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          padding: `${theme.spacing.lg} ${theme.spacing.lg} ${theme.spacing.md}`,
          borderBottom: `1px solid ${theme.colors.border}`,
        }}>
          {title && <h2 style={{ fontSize: theme.font.sizes.lg, fontWeight: 700, color: theme.colors.text, margin: 0 }}>{title}</h2>}
          <button
            onClick={onClose}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              color: theme.colors.textMuted, padding: 4, borderRadius: theme.radius.sm,
              display: 'flex',
            }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Body */}
        <div style={{ padding: theme.spacing.lg, flex: 1 }}>{children}</div>

        {/* Footer */}
        {footer && (
          <div style={{
            padding: `${theme.spacing.md} ${theme.spacing.lg}`,
            borderTop: `1px solid ${theme.colors.border}`,
            display: 'flex', justifyContent: 'flex-end', gap: theme.spacing.sm,
          }}>
            {footer}
          </div>
        )}
      </div>
    </div>
  )
}
