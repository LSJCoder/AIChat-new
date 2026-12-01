<script setup lang="ts">
import { shallowRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const mode = shallowRef<'login' | 'register'>('login')
const email = shallowRef('')
const password = shallowRef('')
const error = shallowRef('')
const pending = shallowRef(false)

async function submit() {
  if (pending.value) return
  pending.value = true
  error.value = ''
  try {
    if (mode.value === 'login') await auth.signIn(email.value, password.value)
    else await auth.signUp(email.value, password.value)
    const redirect = route.query.redirect
    await router.push(typeof redirect === 'string' ? redirect : '/chat')
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : '操作失败'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <main class="page-center">
    <section class="card login-card">
      <h1>AI Assistant</h1>
      <p class="subtitle">{{ mode === 'login' ? '登录后开始对话' : '创建账号' }}</p>

      <form @submit.prevent="submit">
        <label class="field-label" for="email">邮箱</label>
        <input
          id="email"
          v-model="email"
          class="field-input"
          type="email"
          autocomplete="email"
          required
        />

        <label class="field-label password-label" for="password">密码</label>
        <input
          id="password"
          v-model="password"
          class="field-input"
          type="password"
          :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
          minlength="6"
          required
        />

        <p v-if="error" class="error-text" role="alert">{{ error }}</p>

        <button class="btn submit-btn" type="submit" :disabled="pending">
          {{ pending ? '请稍候…' : mode === 'login' ? '登录' : '注册' }}
        </button>
      </form>

      <button class="switch-btn" type="button" @click="mode = mode === 'login' ? 'register' : 'login'">
        {{ mode === 'login' ? '没有账号？去注册' : '已有账号？去登录' }}
      </button>
      <p class="hint">默认管理员：admin@example.com / admin123（可在后端 .env 修改）</p>
    </section>
  </main>
</template>

<style scoped>
.login-card {
  width: 100%;
  max-width: 380px;
}
h1 {
  margin: 0;
  font-size: 1.5rem;
}
.subtitle {
  color: #6b7280;
  margin: 0.35rem 0 1.5rem;
}
.password-label {
  margin-top: 1rem;
}
.submit-btn {
  width: 100%;
  margin-top: 1.25rem;
}
.switch-btn {
  display: block;
  width: 100%;
  margin-top: 1rem;
  border: 0;
  background: transparent;
  color: #2563eb;
  font-size: 0.875rem;
}
.hint {
  margin: 1rem 0 0;
  font-size: 0.75rem;
  color: #9ca3af;
  text-align: center;
}
</style>
