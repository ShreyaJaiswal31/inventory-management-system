import api from './client'
import type { LoginCredentials, TokenResponse } from '../types/auth'

export const loginUser = async (
  credentials: LoginCredentials
): Promise<TokenResponse> => {
  const response = await api.post<TokenResponse>(
    '/auth/token/',
    credentials
  )

  sessionStorage.setItem('access_token', response.data.access)
  sessionStorage.setItem('refresh_token', response.data.refresh)

  return response.data
}

export const logoutUser = (): void => {
  sessionStorage.removeItem('access_token')
  sessionStorage.removeItem('refresh_token')
}