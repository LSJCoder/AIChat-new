import { computed, shallowRef, type Ref } from 'vue'

import {
  appendLocalMessage,
  createConversation,
  getConversation,
  sendMessage,
} from '@/api/chat'
import type { Conversation, Message } from '@/types'

interface ChatState {
  messages: Message[]
  streaming: boolean
  error: string | null
}

/**
 * Owns the full chat lifecycle: conversation selection, history loading,
 * streamed replies, cancellation, and the draft text is left to the view.
 */
export function useChat(conversations: Ref<Conversation[]>) {
  const state = shallowRef<ChatState>({
    messages: [],
    streaming: false,
    error: null,
  })
  const activeId = shallowRef<string | null>(null)
  const hasConversation = computed(() => Boolean(activeId.value))
  let controller: AbortController | null = null

  function patch(changes: Partial<ChatState>) {
    state.value = { ...state.value, ...changes }
  }

  async function select(id: string) {
    controller?.abort()
    activeId.value = id
    patch({ streaming: false, error: null })
    try {
      const detail = await getConversation(id)
      patch({ messages: detail.messages })
    } catch (cause) {
      patch({ error: cause instanceof Error ? cause.message : '加载失败' })
    }
  }

  async function start() {
    const conversation = await createConversation()
    conversations.value = [conversation, ...conversations.value]
    activeId.value = conversation.id
    patch({ messages: [], error: null })
    return conversation.id
  }

  async function send(content: string) {
    const text = content.trim()
    if (!text || state.value.streaming) return

    let id = activeId.value
    if (!id) id = await start()

    patch({
      messages: appendLocalMessage(state.value.messages, text),
      streaming: true,
      error: null,
    })
    controller = new AbortController()
    const assistantIndex = state.value.messages.length
    patch({
      messages: [
        ...state.value.messages,
        {
          id: `local-assistant-${Date.now()}`,
          role: 'assistant',
          content: '',
          created_at: new Date().toISOString(),
        },
      ],
    })

    try {
      await sendMessage(
        id,
        text,
        (delta) => {
          const messages = [...state.value.messages]
          messages[assistantIndex] = {
            ...messages[assistantIndex],
            content: messages[assistantIndex].content + delta,
          }
          patch({ messages })
        },
        controller.signal,
      )
      conversations.value = conversations.value.map((conversation) =>
        conversation.id === id
          ? { ...conversation, message_count: state.value.messages.length }
          : conversation,
      )
    } catch (cause) {
      if (!controller.signal.aborted) {
        patch({ error: cause instanceof Error ? cause.message : '发送失败' })
      }
    } finally {
      controller = null
      patch({ streaming: false })
    }
  }

  function stop() {
    controller?.abort()
  }

  function reset() {
    controller?.abort()
    activeId.value = null
    patch({ messages: [], streaming: false, error: null })
  }

  return { state, activeId, hasConversation, select, start, send, stop, reset }
}
