import { computed, shallowRef } from 'vue'
import { defineStore } from 'pinia'

import { fetchMe, login, register } from '@/api/auth'
import { getToken, setToken } from '@/api/client'
import type { User } from '@/types'

export const useAuthStore = defineStore('auth', () => {
  const user = shallowRef<User | null>(null)
  const token = shallowRef<string | null>(getToken())
  const isAuthenticated = computed(() => Boolean(token.value && user.value))

  async function initialize() {
    if (!token.value) return
    try {
      user.value = await fetchMe()
    } catch {
      logout()
    }
  }

  async function signIn(email: string, password: string) {
    const nextUser = await login(email, password)
    user.value = nextUser
    token.value = getToken()
  }

  async function signUp(email: string, password: string) {
    const nextUser = await register(email, password)
    user.value = nextUser
    token.value = getToken()
  }

  function logout() {
    setToken(null)
    token.value = null
    user.value = null
  }

  return { user, token, isAuthenticated, initialize, signIn, signUp, logout }
})
