import { ref } from 'vue'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import * as chatApi from '@/api/chat'
import { useChat } from '@/composables/useChat'
import type { Conversation, Message } from '@/types'

const conversation: Conversation = {
  id: 'c1',
  title: '新对话',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  message_count: 0,
}

describe('useChat', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('starts a conversation and streams a reply into the placeholder', async () => {
    vi.spyOn(chatApi, 'createConversation').mockResolvedValue({ ...conversation })
    vi.spyOn(chatApi, 'sendMessage').mockImplementation(async (_id, _text, onDelta) => {
      onDelta('你')
      onDelta('好')
    })

    const conversations = ref<Conversation[]>([])
    const chat = useChat(conversations)
    await chat.send('你好呀')

    expect(conversations.value).toHaveLength(1)
    const messages = chat.state.value.messages as Message[]
    expect(messages.map((m) => m.role)).toEqual(['user', 'assistant'])
    expect(messages[0].content).toBe('你好呀')
    expect(messages[1].content).toBe('你好')
    expect(chat.state.value.streaming).toBe(false)
    expect(chat.state.value.error).toBeNull()
  })

  it('loads history when selecting a conversation', async () => {
    const history: Message[] = [
      { id: 'm1', role: 'user', content: '旧问题', created_at: '2026-01-01T00:00:00Z' },
    ]
    vi.spyOn(chatApi, 'getConversation').mockResolvedValue({
      id: 'c1',
      title: '旧对话',
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
      messages: history,
    })

    const chat = useChat(ref([conversation]))
    await chat.select('c1')

    expect(chat.activeId.value).toBe('c1')
    expect(chat.state.value.messages).toEqual(history)
  })

  it('records an error when sending fails', async () => {
    vi.spyOn(chatApi, 'createConversation').mockResolvedValue({ ...conversation })
    vi.spyOn(chatApi, 'sendMessage').mockRejectedValue(new Error('网络错误'))

    const chat = useChat(ref<Conversation[]>([]))
    await chat.send('hi')

    expect(chat.state.value.error).toBe('网络错误')
    expect(chat.state.value.streaming).toBe(false)
  })
})
