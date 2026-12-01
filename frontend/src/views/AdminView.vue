<script setup lang="ts">
import { onMounted, shallowRef } from 'vue'
import { useRouter } from 'vue-router'

import {
  createUser,
  fetchConversations,
  fetchStats,
  fetchUsers,
  toggleUser,
  type AdminConversation,
  type AdminStats,
} from '@/api/admin'
import type { User } from '@/types'

const router = useRouter()

const stats = shallowRef<AdminStats | null>(null)
const users = shallowRef<User[]>([])
const conversations = shallowRef<AdminConversation[]>([])
const error = shallowRef('')

const newEmail = shallowRef('')
const newPassword = shallowRef('')
const newIsAdmin = shallowRef(false)
const creating = shallowRef(false)
const createMessage = shallowRef('')

async function load() {
  try {
    const [nextStats, nextUsers, nextConversations] = await Promise.all([
      fetchStats(),
      fetchUsers(),
      fetchConversations(),
    ])
    stats.value = nextStats
    users.value = nextUsers
    conversations.value = nextConversations
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : '加载失败'
  }
}

onMounted(load)

async function addUser() {
  if (creating.value || !newEmail.value || !newPassword.value) return
  creating.value = true
  createMessage.value = ''
  try {
    await createUser(newEmail.value, newPassword.value, newIsAdmin.value)
    createMessage.value = '用户已创建'
    newEmail.value = ''
    newPassword.value = ''
    newIsAdmin.value = false
    await load()
  } catch (cause) {
    createMessage.value = cause instanceof Error ? cause.message : '创建失败'
  } finally {
    creating.value = false
  }
}

async function toggle(id: string) {
  await toggleUser(id)
  await load()
}

function formatDate(value: string) {
  return new Date(value).toLocaleString('zh-CN')
}
</script>

<template>
  <main class="admin-page">
    <header class="admin-header">
      <div>
        <h1>管理后台</h1>
        <p class="subtitle">系统概览与用户管理</p>
      </div>
      <button class="btn btn-ghost" type="button" @click="router.push('/chat')">
        返回对话
      </button>
    </header>

    <p v-if="error" class="error-text" role="alert">{{ error }}</p>

    <section v-if="stats" class="stat-grid">
      <div class="card stat-card">
        <span class="stat-label">用户数</span>
        <strong class="stat-value">{{ stats.users }}</strong>
      </div>
      <div class="card stat-card">
        <span class="stat-label">对话数</span>
        <strong class="stat-value">{{ stats.conversations }}</strong>
      </div>
      <div class="card stat-card">
        <span class="stat-label">消息数</span>
        <strong class="stat-value">{{ stats.messages }}</strong>
      </div>
    </section>

    <section class="card panel">
      <h2>创建用户</h2>
      <div class="create-form">
        <input v-model="newEmail" class="field-input" type="email" placeholder="邮箱" />
        <input
          v-model="newPassword"
          class="field-input"
          type="password"
          placeholder="密码（至少 6 位）"
        />
        <label class="checkbox-label">
          <input v-model="newIsAdmin" type="checkbox" />
          管理员
        </label>
        <button class="btn" type="button" :disabled="creating" @click="addUser">
          {{ creating ? '创建中…' : '创建' }}
        </button>
      </div>
      <p v-if="createMessage" class="form-message">{{ createMessage }}</p>
    </section>

    <section class="card panel">
      <h2>用户列表</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.email }}</td>
              <td>{{ user.is_admin ? '管理员' : '普通用户' }}</td>
              <td>{{ user.is_active ? '启用' : '停用' }}</td>
              <td>{{ formatDate(user.created_at) }}</td>
              <td>
                <button class="btn btn-ghost small-btn" type="button" @click="toggle(user.id)">
                  {{ user.is_active ? '停用' : '启用' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="card panel">
      <h2>最近对话</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>标题</th>
              <th>用户</th>
              <th>更新时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in conversations" :key="item.id">
              <td>{{ item.title }}</td>
              <td>{{ item.user_email }}</td>
              <td>{{ formatDate(item.updated_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!conversations.length" class="empty">暂无对话。</p>
    </section>
  </main>
</template>

<style scoped>
.admin-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 2rem 1.25rem 4rem;
}
.admin-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
}
h1 {
  margin: 0;
  font-size: 1.6rem;
}
.subtitle {
  color: #6b7280;
  margin: 0.25rem 0 0;
}
.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}
.stat-card {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}
.stat-label {
  font-size: 0.875rem;
  color: #6b7280;
}
.stat-value {
  font-size: 2rem;
}
.panel {
  margin-bottom: 1.25rem;
}
.panel h2 {
  font-size: 1.1rem;
  margin: 0 0 1rem;
}
.create-form {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  flex-wrap: wrap;
}
.create-form .field-input {
  width: auto;
  flex: 1;
  min-width: 180px;
}
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.875rem;
}
.form-message {
  margin: 0.75rem 0 0;
  font-size: 0.875rem;
  color: #2563eb;
}
.table-wrap {
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}
th,
td {
  text-align: left;
  padding: 0.6rem 0.5rem;
  border-bottom: 1px solid #e5e7eb;
}
th {
  color: #6b7280;
  font-weight: 600;
}
.small-btn {
  padding: 0.3rem 0.6rem;
  font-size: 0.8rem;
}
.empty {
  color: #9ca3af;
}
@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: 1fr;
  }
}
</style>
