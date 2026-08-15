import React, { createContext, useCallback, useEffect, useState } from 'react'
import { authApi } from '../api/auth'
import type { User, UserRole } from '../types'

interface AuthContextValue {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  isPatient: () => boolean
  isAshaWorker: () => boolean
  isPhcStaff: () => boolean
  isAdmin: () => boolean
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('token'))
  const [isLoading, setIsLoading] = useState(true)

  // On mount: validate stored token
  useEffect(() => {
    const storedToken = localStorage.getItem('token')
    if (!storedToken) {
      setIsLoading(false)
      return
    }
    authApi.me()
      .then(userData => {
        setUser(userData)
        setToken(storedToken)
      })
      .catch(() => {
        localStorage.removeItem('token')
        setToken(null)
        setUser(null)
      })
      .finally(() => setIsLoading(false))
  }, [])

  const login = useCallback(async (email: string, password: string) => {
    const response = await authApi.login({ email, password })
    localStorage.setItem('token', response.access_token)
    setToken(response.access_token)
    setUser({
      id: response.user_id,
      email: response.email,
      full_name: response.full_name,
      role: response.role,
    })
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('token')
    setToken(null)
    setUser(null)
    window.location.href = '/login'
  }, [])

  const hasRole = (role: UserRole) => user?.role === role
  const isPatient = () => hasRole('PATIENT')
  const isAshaWorker = () => hasRole('ASHA_WORKER')
  const isPhcStaff = () => hasRole('PHC_STAFF')
  const isAdmin = () => hasRole('ADMIN')

  return (
    <AuthContext.Provider value={{
      user,
      token,
      isAuthenticated: !!user,
      isLoading,
      login,
      logout,
      isPatient,
      isAshaWorker,
      isPhcStaff,
      isAdmin,
    }}>
      {children}
    </AuthContext.Provider>
  )
}
