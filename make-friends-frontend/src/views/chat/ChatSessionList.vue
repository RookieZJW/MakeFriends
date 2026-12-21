<template>
  <aside class="side-pane side-pane--left glass-card session-pane">
    <!-- 顶部标题 -->
    <div class="sp-head">
      <div class="sp-head__title">
        <span class="sp-dot"></span>
        <span>消息</span>
      </div>
      <span class="sp-head__count" v-if="totalUnread > 0">
        {{ totalUnread > 99 ? '99+' : totalUnread }} 条未读
      </span>
    </div>

    <!-- 会话列表 -->
    <div class="sp-list" v-loading="loading">
      <button
        v-for="s in sessions"
        :key="s.id"
        type="button"
        class="sp-item"
        :class="{ active: String(s.id) === String(activeId) }"
        @click="onSelect(s)"
      >
        <span class="sp-avatar">
          <el-avatar :size="42" :src="resolveAvatar(s.avatar, s.nickname)" />
          <i class="sp-online" v-if="s.online"></i>
        </span>

        <span class="sp-meta">
          <span class="sp-row1">
            <span class="sp-name">{{ s.nickname || '未知用户' }}</span>
            <span class="sp-time">{{ formatRelativeTime(s.lastTime || s.updatedAt) }}</span>
          </span>
          <span class="sp-row2">
            <span class="sp-last">{{ s.lastMessage || '暂无消息' }}</span>
            <span class="sp-badge" v-if="s.unreadCount > 0">
              {{ s.unreadCount > 99 ? '99+' : s.unreadCount }}
            </span>
          </span>
        </span>

        <span class="sp-del" title="删除会话" @click.stop="onDelete(s)">
          <el-icon><Delete /></el-icon>
        </span>
      </button>

      <!-- 空状态 -->
      <div class="sp-empty" v-if="!loading && sessions.length === 0">
        <div class="sp-empty__emoji">💬</div>
        <p class="sp-empty__text">还没有任何会话<br />去喜欢一个人开启聊天吧～</p>
        <button class="sp-empty__btn" @click="$router.push('/home')">去发现</button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { getChatList, deleteSession } from '@/api/chat'
import { resolveAvatar, formatRelativeTime } from '@/utils/format'

const props = defineProps({
  activeId: { type: [String, Number], default: '' }
})

const router = useRouter()
const loading = ref(false)
const sessions = ref([])

const totalUnread = computed(() =>
  sessions.value.reduce((sum, s) => sum + (Number(s.unreadCount) || 0), 0)
)

// 统一字段名：后端 ChatSessionVO 返回 { id, userId, nickname, avatar, lastMessage, unreadCount, lastMsgTime }
function normalize(list) {
  return (Array.isArray(list) ? list : []).map(s => ({
    ...s,
    nickname: s.nickname || s.peerNickname || '未知用户',
    avatar: s.avatar || s.peerAvatar || '',
    lastMessage: s.lastMessage || s.lastMsg || '',
    lastTime: s.lastMsgTime || s.lastTime || s.updatedAt,
    unreadCount: s.unreadCount || 0
  }))
}

async function loadList() {
  loading.value = true
  try {
    const res = await getChatList()
    sessions.value = normalize(res.data || res || [])
  } catch (e) {
    sessions.value = []
  } finally {
    loading.value = false
  }
}

function onSelect(s) {
  if (String(s.id) === String(props.activeId)) return
  router.push(`/chat/${s.id}`)
}

async function onDelete(s) {
  try {
    await ElMessageBox.confirm(
      `确定要删除与「${s.nickname || '该用户'}」的会话吗？\n删除后将从列表中移除，对方仍能看到聊天记录。`,
      '删除会话',
      { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' }
    )
  } catch (err) {
    return
  }
  try {
    await deleteSession(s.id)
    ElMessage.success('会话已删除')
    // 删除的是当前正在查看的会话 → 回到空状态
    if (String(s.id) === String(props.activeId)) router.push('/chat')
    await loadList()
  } catch (err) {
    ElMessage.error(err?.response?.data?.message || err?.message || '删除失败')
  }
}

let refreshTimer = null
onMounted(() => {
  loadList()
  // 15 秒刷新一次：同步未读数与对方在线状态
  refreshTimer = setInterval(loadList, 15 * 1000)
})
onBeforeUnmount(() => {
  if (refreshTimer) clearInterval(refreshTimer)
  refreshTimer = null
})
</script>

<style lang="scss" scoped>
.session-pane {
  display: flex;
  flex-direction: column;
  overflow: hidden !important;
  min-width: 0;
}

/* ===== 顶部标题 ===== */
.sp-head {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 13px 12px 10px;
  border-bottom: 1px solid var(--theme-card-border, rgba(168, 85, 247, 0.18));
}

.sp-head__title {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 15px;
  font-weight: 800;
  color: var(--theme-text-primary, #2d2d3a);
}

.sp-dot {
  width: 4px;
  height: 15px;
  border-radius: 2px;
  background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
}

.sp-head__count {
  flex-shrink: 0;
  padding: 2px 7px;
  border-radius: 999px;
  background: rgba(244, 63, 94, 0.12);
  color: #E14D6E;
  font-size: 10.5px;
  font-weight: 700;
}

/* ===== 滚动列表 ===== */
.sp-list {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 6px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  scrollbar-width: thin;
  scrollbar-color: var(--theme-primary, rgba(168, 85, 247, 0.38)) transparent;

  &::-webkit-scrollbar { width: 6px; }
  &::-webkit-scrollbar-track { background: transparent; }
  &::-webkit-scrollbar-thumb {
    background: var(--theme-primary, rgba(168, 85, 247, 0.32));
    border-radius: 999px;
  }
}

/* ===== 单条会话 ===== */
.sp-item {
  position: relative;
  width: 100%;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 8px 8px;
  border: none;
  border-radius: 12px;
  background: transparent;
  cursor: pointer;
  text-align: left;
  font-family: inherit;
  transition: background 0.18s ease, box-shadow 0.18s ease;

  &:hover {
    background: var(--theme-primary-soft, rgba(168, 85, 247, 0.1));
    .sp-del { opacity: 1; }
  }

  &.active {
    background: var(--theme-primary-soft, rgba(168, 85, 247, 0.14));
    box-shadow: inset 0 0 0 1px var(--theme-card-border, rgba(168, 85, 247, 0.3));

    .sp-name { color: var(--theme-text-primary, #2d2d3a); }
  }
}

.sp-avatar {
  position: relative;
  flex-shrink: 0;
  display: flex;

  .sp-online {
    position: absolute;
    right: 1px;
    bottom: 1px;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #22c55e;
    border: 2px solid var(--theme-card-bg, #fff);
  }
}

.sp-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.sp-row1,
.sp-row2 {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.sp-name {
  flex: 1;
  min-width: 0;
  font-size: 13.5px;
  font-weight: 650;
  color: var(--theme-text-primary, #2d2d3a);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sp-time {
  flex-shrink: 0;
  font-size: 10.5px;
  color: var(--theme-text-muted, #8a8a9a);
}

.sp-last {
  flex: 1;
  min-width: 0;
  font-size: 11.5px;
  color: var(--theme-text-secondary, #5d5d70);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sp-badge {
  flex-shrink: 0;
  min-width: 17px;
  height: 17px;
  padding: 0 5px;
  border-radius: 999px;
  background: #F26084;
  color: #fff;
  font-size: 10.5px;
  font-weight: 700;
  line-height: 17px;
  text-align: center;
}

/* 删除按钮：悬停浮现 */
.sp-del {
  position: absolute;
  right: 5px;
  bottom: 6px;
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 7px;
  background: rgba(244, 63, 94, 0.14);
  color: #E14D6E;
  opacity: 0;
  transition: opacity 0.18s ease, background 0.18s ease;

  &:hover {
    background: #F26084;
    color: #fff;
  }
}

/* ===== 空状态 ===== */
.sp-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 30px 12px;
  text-align: center;
}

.sp-empty__emoji {
  font-size: 38px;
  line-height: 1;
}

.sp-empty__text {
  margin: 0;
  font-size: 11.5px;
  line-height: 1.6;
  color: var(--theme-text-muted, #8a8a9a);
}

.sp-empty__btn {
  margin-top: 2px;
  padding: 6px 16px;
  border: none;
  border-radius: 999px;
  background: var(--theme-bubble-mine, linear-gradient(135deg, #c084fc, #FF7A9A));
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}

/* ===== 紧凑屏 ===== */
@media (max-width: 1100px) {
  .sp-head { padding: 11px 10px 8px; }
  .sp-head__title { font-size: 14px; }
  .sp-item { padding: 7px 6px; gap: 8px; }
  .sp-name { font-size: 12.5px; }
  .sp-last { font-size: 11px; }
  .sp-time { font-size: 9.5px; }
  .sp-avatar :deep(.el-avatar) { --el-avatar-size: 36px !important; }
}
</style>
