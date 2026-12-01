export interface User {
  id: string
  email: string
  is_admin: boolean
  is_active: boolean
  created_at: string
}

export interface Conversation {
  id: string
  title: string
  created_at: string
  updated_at: string
  message_count: number
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface ConversationDetail extends Omit<Conversation, 'message_count'> {
  messages: Message[]
}

export interface ApiErrorBody {
  detail?: string
}
