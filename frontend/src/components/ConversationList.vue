<script setup lang="ts">
import type { Conversation } from '@/types'

defineProps<{
  items: Conversation[]
  activeId: string | null
}>()

const emit = defineEmits<{
  select: [id: string]
  create: []
  remove: [id: string]
}>()
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <strong>对话列表</strong>
      <button class="btn new-btn" type="button" @click="emit('create')">＋ 新对话</button>
    </div>
    <ul v-if="items.length" class="list">
      <li v-for="item in items" :key="item.id" class="list-item">
        <button
          type="button"
          class="conversation-btn"
          :class="{ active: item.id === activeId }"
          @click="emit('select', item.id)"
        >
          <span class="title">{{ item.title }}</span>
          <span class="meta">{{ item.message_count }} 条消息</span>
        </button>
        <button
          class="delete-btn"
          type="button"
          :aria-label="`删除 ${item.title}`"
          @click="emit('remove', item.id)"
        >
          ×
        </button>
      </li>
    </ul>
    <p v-else class="empty">还没有对话，点“新对话”开始吧。</p>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  border-right: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
  padding: 1rem;
  background: #fff;
  flex-shrink: 0;
}
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
}
.new-btn {
  padding: 0.35rem 0.65rem;
  font-size: 0.8rem;
}
.list {
  list-style: none;
  padding: 0;
  margin: 0;
  overflow-y: auto;
}
.list-item {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  margin-bottom: 0.35rem;
}
.conversation-btn {
  flex: 1;
  min-width: 0;
  text-align: left;
  border: 0;
  background: transparent;
  border-radius: 0.5rem;
  padding: 0.55rem 0.65rem;
}
.conversation-btn:hover {
  background: #f3f4f6;
}
.conversation-btn.active {
  background: #eff6ff;
}
.title {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 0.9rem;
}
.meta {
  display: block;
  font-size: 0.75rem;
  color: #9ca3af;
  margin-top: 0.15rem;
}
.delete-btn {
  border: 0;
  background: transparent;
  color: #9ca3af;
  font-size: 1.1rem;
  padding: 0.2rem 0.4rem;
}
.delete-btn:hover {
  color: #dc2626;
}
.empty {
  color: #9ca3af;
  font-size: 0.875rem;
  line-height: 1.6;
}
</style>
