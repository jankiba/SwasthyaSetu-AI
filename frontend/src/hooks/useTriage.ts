import { useCallback, useState } from 'react'
import { triageApi } from '../api/triage'
import type { TriageResponse } from '../types'

export function useTriage() {
  const [result, setResult] = useState<TriageResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [processingStep, setProcessingStep] = useState(0)

  const analyze = useCallback(async (symptomsText: string, language: 'en' | 'gu' = 'en') => {
    setIsLoading(true)
    setError(null)
    setProcessingStep(1)

    // Animate through steps with a delay
    const stepTimings = [0, 800, 1600, 2400]
    stepTimings.forEach((delay, index) => {
      setTimeout(() => setProcessingStep(index + 1), delay)
    })

    try {
      const data = await triageApi.analyze({ raw_input: symptomsText, input_language: language })
      setResult(data)
      return data
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'Analysis failed. Please try again.'
      setError(message)
      return null
    } finally {
      setIsLoading(false)
      setProcessingStep(0)
    }
  }, [])

  const reset = useCallback(() => {
    setResult(null)
    setError(null)
    setProcessingStep(0)
  }, [])

  return { result, isLoading, error, processingStep, analyze, reset }
}
