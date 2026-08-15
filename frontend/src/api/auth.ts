import client from './client'
import type { LoginCredentials, LoginResponse, User } from '../types'

export const authApi = {
  login: (credentials: LoginCredentials) => {
    // Backend uses OAuth2PasswordRequestForm which requires form-urlencoded
    // with field name "username" (not "email")
    const form = new URLSearchParams()
    form.append('username', credentials.email)
    form.append('password', credentials.password)
    return client
      .post<LoginResponse>('/auth/login', form, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      })
      .then(r => r.data)
  },

  me: () =>
    client.get<User>('/auth/me').then(r => r.data),

  logout: () =>
    client.post('/auth/logout').then(r => r.data),
}
