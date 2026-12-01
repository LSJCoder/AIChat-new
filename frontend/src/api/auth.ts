import { request, setToken } from './client'
import type { User } from '@/types'

interface TokenResponse {
  access_token: string
  user: User
}

async function loginOrRegister(path: string, email: string, password: string) {
  const data = await request<TokenResponse>(path, {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
  setToken(data.access_token)
  return data.user
}

export function login(email: string, password: string) {
  return loginOrRegister('/api/v1/auth/login', email, password)
}

export function register(email: string, password: string) {
  return loginOrRegister('/api/v1/auth/register', email, password)
}

export function fetchMe() {
  return request<User>('/api/v1/auth/me')
}
