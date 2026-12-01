import { request, streamPost } from './client'
import type { Conversation, ConversationDetail, Message } from '@/types'

export function listConversations() {
  return request<Conversation[]>('/api/v1/conversations')
}

export function createConversation(title = '新对话') {
  return request<Conversation>('/api/v1/conversations', {
    method: 'POST',
    body: JSON.stringify({ title }),
  })
}

export function getConversation(id: string) {
  return request<ConversationDetail>(`/api/v1/conversations/${id}`)
}

export function deleteConversation(id: string) {
  return request<void>(`/api/v1/conversations/${id}`, { method: 'DELETE' })
}

export function sendMessage(
  conversationId: string,
  content: string,
  onDelta: (delta: string) => void,
  signal?: AbortSignal,
) {
  return streamPost(
    `/api/v1/chat/${conversationId}/messages`,
    { content, stream: true },
    onDelta,
    signal,
  )
}

export function appendLocalMessage(messages: Message[], content: string): Message[] {
  return [
    ...messages,
    {
      id: `local-${Date.now()}`,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
    },
  ]
}
