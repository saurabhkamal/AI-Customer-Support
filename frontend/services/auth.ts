import { api } from '@/lib/api'
import type { TokenResponse, User } from '@/types'

export const authService = {
  async login(email: string, password: string): Promise<TokenResponse> {
    return api.post<TokenResponse>('/auth/login', { email, password })
  },

  async signup(email: string, password: string, name: string, role: string): Promise<TokenResponse> {
    return api.post<TokenResponse>('/auth/signup', { email, password, name, role })
  },

  async getMe(): Promise<User> {
    return api.get<User>('/auth/me')
  },

  async refresh(refreshToken: string): Promise<TokenResponse> {
    return api.post<TokenResponse>('/auth/refresh', { refresh_token: refreshToken })
  },
}
