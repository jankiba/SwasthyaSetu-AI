import React, { useEffect, useRef, useState } from 'react'
import { Mic, MicOff, Square } from 'lucide-react'
import { theme } from '../theme'
import { Spinner } from './ui/Spinner'

interface MicrophoneButtonProps {
  onTranscription: (text: string) => void
  language?: 'en-US' | 'gu-IN'
  disabled?: boolean
}

type State = 'idle' | 'recording' | 'processing'

// Type the Web Speech API
interface SpeechRecognitionEvent extends Event {
  results: SpeechRecognitionResultList
}
interface SpeechRecognitionErrorEvent extends Event {
  error: string
}
interface SpeechRecognitionInstance extends EventTarget {
  lang: string
  continuous: boolean
  interimResults: boolean
  start(): void
  stop(): void
  onresult: ((e: SpeechRecognitionEvent) => void) | null
  onerror: ((e: SpeechRecognitionErrorEvent) => void) | null
  onend: (() => void) | null
}

declare global {
  interface Window {
    SpeechRecognition: new () => SpeechRecognitionInstance
    webkitSpeechRecognition: new () => SpeechRecognitionInstance
  }
}

export function MicrophoneButton({ onTranscription, language = 'en-US', disabled = false }: MicrophoneButtonProps) {
  const [state, setState] = useState<State>('idle')
  const [supported, setSupported] = useState(true)
  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null)

  useEffect(() => {
    const SpeechRec = window.SpeechRecognition ?? window.webkitSpeechRecognition
    if (!SpeechRec) {
      setSupported(false)
      return
    }
    const recognition = new SpeechRec()
    recognition.lang = language
    recognition.continuous = false
    recognition.interimResults = false

    recognition.onresult = (e: SpeechRecognitionEvent) => {
      const transcript = Array.from(e.results)
        .map((r: SpeechRecognitionResult) => r[0].transcript)
        .join(' ')
      setState('processing')
      onTranscription(transcript)
      setTimeout(() => setState('idle'), 800)
    }

    recognition.onerror = () => setState('idle')
    recognition.onend = () => {
      if (state === 'recording') setState('idle')
    }

    recognitionRef.current = recognition
  }, [language, onTranscription, state])

  if (!supported) {
    return (
      <div style={{
        padding: theme.spacing.md,
        background: theme.colors.warningLight,
        border: `1px solid #FDBA74`,
        borderRadius: theme.radius.md,
        fontSize: theme.font.sizes.sm,
        color: theme.colors.warning,
        display: 'flex', alignItems: 'center', gap: 8,
      }}>
        <MicOff size={16} />
        Voice input not available in this browser
      </div>
    )
  }

  const handleClick = () => {
    if (disabled) return
    if (state === 'idle') {
      recognitionRef.current?.start()
      setState('recording')
    } else if (state === 'recording') {
      recognitionRef.current?.stop()
      setState('idle')
    }
  }

  const isRecording = state === 'recording'
  const isProcessing = state === 'processing'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: theme.spacing.md }}>
      <button
        onClick={handleClick}
        disabled={disabled || isProcessing}
        style={{
          width: 80, height: 80,
          borderRadius: '50%',
          border: 'none',
          cursor: disabled || isProcessing ? 'not-allowed' : 'pointer',
          background: isRecording ? theme.colors.danger : theme.colors.primary,
          color: theme.colors.white,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          boxShadow: isRecording
            ? `0 0 0 0 ${theme.colors.danger}40, ${theme.shadow.lg}`
            : theme.shadow.md,
          animation: isRecording ? 'micPulse 1.4s ease-in-out infinite' : undefined,
          transition: 'background 0.2s, box-shadow 0.2s',
          opacity: disabled ? 0.6 : 1,
        }}
        aria-label={isRecording ? 'Stop recording' : 'Start voice input'}
      >
        {isProcessing
          ? <Spinner size={24} color="#fff" label="" />
          : isRecording
            ? <Square size={28} fill="white" />
            : <Mic size={28} />}
      </button>
      <span style={{
        fontSize: theme.font.sizes.sm,
        color: isRecording ? theme.colors.danger : theme.colors.textMuted,
        fontWeight: isRecording ? 600 : 400,
      }}>
        {isProcessing ? 'Processing...' : isRecording ? 'Tap to stop' : 'Tap to speak'}
      </span>

      <style>{`
        @keyframes micPulse {
          0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.4); }
          70% { box-shadow: 0 0 0 20px rgba(220, 38, 38, 0); }
          100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
        }
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.6; }
        }
      `}</style>
    </div>
  )
}
