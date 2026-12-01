<script setup lang="ts">
import { onMounted, shallowRef } from 'vue'
import { useRouter } from 'vue-router'

import ConversationList from '@/components/ConversationList.vue'
import MessageBubble from '@/components/MessageBubble.vue'
import { deleteConversation, listConversations } from '@/api/chat'
import { useChat } from '@/composables/useChat'
import { useAuthStore } from '@/stores/auth'
import type { Conversation } from '@/types'

const auth = useAuthStore()
const router = useRouter()

const conversations = shallowRef<Conversation[]>([])
const draft = shallowRef('')
const loadingList = shallowRef(true)
const chat = useChat(conversations)

onMounted(async () => {
  try {
    conversations.value = await listConversations()
  } finally {
    loadingList.value = false
  }
})

async function createNew() {
  await chat.start()
  draft.value = ''
}

async function remove(id: string) {
  await deleteConversation(id)
  conversations.value = conversations.value.filter((item) => item.id !== id)
  if (chat.activeId.value === id) chat.reset()
}

async function submit() {
  const text = draft.value.trim()
  if (!text || chat.state.value.streaming) return
  draft.value = ''
  await chat.send(text)
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    void submit()
  }
}

async function logout() {
  auth.logout()
  await router.push('/login')
}
</script>

<template>
  <div class="chat-layout">
    <ConversationList
      :items="conversations"
      :active-id="chat.activeId.value"
      @select="chat.select"
      @create="createNew"
      @remove="remove"
    />

    <main class="main-panel">
      <header class="topbar">
        <span class="brand">AI Assistant</span>
        <div class="topbar-actions">
          <button class="btn btn-ghost" type="button" @click="router.push('/admin')">
            管理
          </button>
          <span class="user-email">{{ auth.user?.email }}</span>
          <button class="btn btn-ghost" type="button" @click="logout">退出</button>
        </div>
      </header>

      <section class="messages">
        <div v-if="loadingList" class="placeholder">加载中…</div>
        <template v-else-if="chat.state.value.messages.length">
          <MessageBubble
            v-for="message in chat.state.value.messages"
            :key="message.id"
            :message="message"
          />
        </template>
        <div v-else class="placeholder">
          <h2>开始一段对话</h2>
          <p>输入你的问题，AI 会流式作答。</p>
        </div>
        <p v-if="chat.state.value.error" class="error-text" role="alert">
          {{ chat.state.value.error }}
        </p>
      </section>

      <footer class="composer">
        <textarea
          v-model="draft"
          class="composer-input"
          rows="3"
          placeholder="输入消息，Enter 发送，Shift+Enter 换行"
          :disabled="chat.state.value.streaming"
          @keydown="onKeydown"
        ></textarea>
        <div class="composer-actions">
          <button
            v-if="chat.state.value.streaming"
            class="btn btn-ghost"
            type="button"
            @click="chat.stop"
          >
            停止生成
          </button>
          <button
            class="btn send-btn"
            type="button"
            :disabled="!draft.trim() || chat.state.value.streaming"
            @click="submit"
          >
            发送
          </button>
        </div>
      </footer>
    </main>
  </div>
</template>

<style scoped>
.chat-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}
.main-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: #f9fafb;
}
.topbar {
  height: 3.5rem;
  border-bottom: 1px solid #e5e7eb;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1.25rem;
  flex-shrink: 0;
}
.brand {
  font-weight: 700;
}
.topbar-actions {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.topbar-actions .btn {
  padding: 0.35rem 0.7rem;
  font-size: 0.8rem;
}
.user-email {
  font-size: 0.85rem;
  color: #6b7280;
}
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
}
.placeholder {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  text-align: center;
}
.placeholder h2 {
  margin: 0 0 0.5rem;
  color: #4b5563;
}
.composer {
  border-top: 1px solid #e5e7eb;
  background: #fff;
  padding: 1rem 1.25rem;
  flex-shrink: 0;
}
.composer-input {
  width: 100%;
  resize: none;
  border: 1px solid #d1d5db;
  border-radius: 0.5rem;
  padding: 0.65rem 0.75rem;
  outline: none;
}
.composer-input:focus {
  border-color: #2563eb;
}
.composer-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  margin-top: 0.5rem;
}
.send-btn {
  min-width: 5rem;
}
</style>
