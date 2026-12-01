<script setup lang="ts">
import { computed } from 'vue'

import type { Message } from '@/types'

const props = defineProps<{
  message: Message
}>()

const isUser = computed(() => props.message.role === 'user')
const label = computed(() => (isUser.value ? '我' : 'AI'))
</script>

<template>
  <article class="bubble-row" :class="isUser ? 'mine' : 'theirs'">
    <div class="avatar">{{ label }}</div>
    <div class="bubble">
      <div class="role">{{ label }}</div>
      <p class="content">{{ message.content || '……' }}</p>
    </div>
  </article>
</template>

<style scoped>
.bubble-row {
  display: flex;
  gap: 0.6rem;
  margin-bottom: 1rem;
  align-items: flex-start;
}
.bubble-row.mine {
  flex-direction: row-reverse;
}
.avatar {
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: #e5e7eb;
  color: #4b5563;
  font-size: 0.75rem;
  flex-shrink: 0;
}
.mine .avatar {
  background: #2563eb;
  color: #fff;
}
.bubble {
  max-width: min(80%, 640px);
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 0.75rem;
  padding: 0.65rem 0.85rem;
}
.mine .bubble {
  background: #eff6ff;
  border-color: #dbeafe;
}
.role {
  font-size: 0.75rem;
  color: #9ca3af;
  margin-bottom: 0.25rem;
}
.content {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.6;
}
</style>
