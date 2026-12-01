import { createRouter, createWebHistory } from 'vue-router'

import { getToken } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/chat' },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { public: true },
    },
    {
      path: '/chat',
      name: 'chat',
      component: () => import('@/views/ChatView.vue'),
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('@/views/AdminView.vue'),
      meta: { requiresAdmin: true },
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!getToken() && !to.meta.public) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.public && getToken()) {
    return { name: 'chat' }
  }
  if (to.meta.requiresAdmin) {
    if (!auth.user) await auth.initialize()
    if (!auth.user?.is_admin) return { name: 'chat' }
  }
  return true
})

export default router
