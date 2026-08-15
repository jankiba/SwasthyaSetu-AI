import React, { createContext, useCallback, useState } from 'react'
import en, { type TranslationKey } from '../i18n/en'
import gu from '../i18n/gu'

type Language = 'en' | 'gu'

interface LanguageContextValue {
  language: Language
  setLanguage: (lang: Language) => void
  t: (key: TranslationKey) => string
}

export const LanguageContext = createContext<LanguageContextValue | null>(null)

const translations: Record<Language, Record<TranslationKey, string>> = { en, gu }

export function LanguageProvider({ children }: { children: React.ReactNode }) {
  const [language, setLanguageState] = useState<Language>(() => {
    const stored = localStorage.getItem('language')
    return (stored === 'gu' ? 'gu' : 'en') as Language
  })

  const setLanguage = useCallback((lang: Language) => {
    localStorage.setItem('language', lang)
    setLanguageState(lang)
  }, [])

  const t = useCallback((key: TranslationKey): string => {
    return translations[language][key] ?? translations.en[key] ?? key
  }, [language])

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  )
}
