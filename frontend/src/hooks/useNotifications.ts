import { useCallback, useEffect, useState } from 'react'
import { notificationsApi } from '../api/notifications'
import type { Notification } from '../types'
import { useAuth } from './useAuth'

export function useNotifications() {
  const { isAuthenticated } = useAuth()
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [isLoading, setIsLoading] = useState(false)

  const unreadCount = notifications.filter(n => !n.read).length

  const fetch = useCallback(async () => {
    if (!isAuthenticated) return
    setIsLoading(true)
    try {
      const data = await notificationsApi.list()
      setNotifications(data)
    } catch {
      // silently fail for notifications
    } finally {
      setIsLoading(false)
    }
  }, [isAuthenticated])

  const markRead = useCallback(async (id: number) => {
    await notificationsApi.markRead(id)
    setNotifications(prev => prev.map(n => n.id === id ? { ...n, read: true } : n))
  }, [])

  const markAllRead = useCallback(async () => {
    await notificationsApi.markAllRead()
    setNotifications(prev => prev.map(n => ({ ...n, read: true })))
  }, [])

  useEffect(() => {
    fetch()
    // Poll every 2 minutes
    const interval = setInterval(fetch, 120_000)
    return () => clearInterval(interval)
  }, [fetch])

  return { notifications, unreadCount, isLoading, fetch, markRead, markAllRead }
}
