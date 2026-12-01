import { request } from './client'
import type { User } from '@/types'

export interface AdminStats {
  users: number
  conversations: number
  messages: number
}

export interface AdminConversation {
  id: string
  title: string
  user_email: string
  updated_at: string
}

export function fetchStats() {
  return request<AdminStats>('/api/v1/admin/stats')
}

export function fetchUsers() {
  return request<User[]>('/api/v1/admin/users')
}

export function fetchConversations() {
  return request<AdminConversation[]>('/api/v1/admin/conversations')
}

export function createUser(email: string, password: string, isAdmin: boolean) {
  return request<User>('/api/v1/admin/users', {
    method: 'POST',
    body: JSON.stringify({ email, password, is_admin: isAdmin }),
  })
}

export function toggleUser(id: string) {
  return request<User>(`/api/v1/admin/users/${id}/toggle`, { method: 'PATCH' })
}
