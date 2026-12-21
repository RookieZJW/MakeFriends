<template>
  <div class="ai-chat-view">
    <aside class="ai-side glass-card">
      <div class="side-decor decor-1"></div>
      <div class="side-decor decor-2"></div>

      <div class="character-avatar-wrap">
        <div class="avatar-ring avatar-ring--outer"></div>
        <div class="avatar-ring avatar-ring--inner"></div>
        <div class="character-avatar">{{ character.avatar }}</div>
        <span class="avatar-badge">
          <el-icon><MagicStick /></el-icon>
        </span>
      </div>

      <div class="character-name">{{ character.name || 'AI 角色' }}</div>

      <div class="character-tags">
        <span class="tag-chip tag-gender">{{ character.gender === 'female' ? '👩 女性' : character.gender === 'male' ? '👨 男性' : '🧑 中性' }}</span>
        <span class="tag-chip tag-tone">{{ character.tone }}</span>
        <span class="tag-chip tag-personality">{{ character.personality }}</span>
      </div>

      <div class="character-desc">
        {{ character.description || '暂无描述，点击编辑按钮为你的 AI 角色添加一段独特的介绍吧～' }}
      </div>

      <button class="edit-btn" @click="openEditDialog">
        <el-icon><EditPen /></el-icon>
        <span>编辑角色</span>
      </button>

      <div class="side-stats">
        <div class="stat-item">
          <div class="stat-value">{{ messages.length }}</div>
          <div class="stat-label">消息</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-value">{{ character.createdAt ? formatTime(character.createdAt) : '--' }}</div>
          <div class="stat-label">创建</div>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <div class="stat-value">{{ character.updatedAt ? formatTime(character.updatedAt) : '--' }}</div>
          <div class="stat-label">更新</div>
        </div>
      </div>
    </aside>

    <main class="ai-main glass-card">
      <header class="chat-header">
        <div class="header-left">
          <div class="chat-title">{{ character.name || 'AI 聊天' }}</div>
          <div class="chat-subtitle">共 {{ totalCount }} 条消息</div>
        </div>
        <div class="header-right">
          <span class="status-dot" :class="{ active: !loading }"></span>
          <span class="status-text">{{ loading ? '加载中' : '在线' }}</span>
        </div>
      </header>

      <div class="messages-area" ref="messagesArea" @scroll="onScroll">
        <div class="load-more-tip" v-if="hasMore">
          <template v-if="loadingMore">⏳ 加载中...</template>
          <template v-else>⬆️ 上滑加载更多历史消息</template>
        </div>
        <div class="load-more-tip no-more" v-else-if="messages.length > 0">
          — 以上就是全部消息了 —
        </div>

        <div
          v-for="m in messages"
          :key="m.id || m.createdAt"
          class="msg-row"
          :class="{ mine: m.role === 'user' }"
        >
          <div class="msg-avatar" :class="{ mine: m.role === 'user' }">
            <template v-if="m.role === 'user'">
              {{ userStore.userInfo?.avatar ? '' : '我' }}
            </template>
            <template v-else>
              {{ character.avatar || '🤖' }}
            </template>
          </div>
          <div class="msg-body">
            <div class="bubble" :class="{ mine: m.role === 'user', typing: m._typing, markdown: m.role !== 'user' && !m._typing }">
              <template v-if="m._typing">
                <span class="typing-dots">
                  <span></span><span></span><span></span>
                </span>
              </template>
              <!-- 用户消息纯文本；AI 回复渲染为 Markdown 富文本 -->
              <template v-else-if="m.role === 'user'">{{ m.content }}</template>
              <div v-else class="md-body" v-html="renderContent(m.content)"></div>
            </div>
            <div class="msg-time">{{ formatTime(m.createdAt) }}</div>
          </div>
        </div>

        <div class="msg-empty" v-if="!loading && messages.length === 0">
          <div class="empty-icon">💬</div>
          <div class="empty-title">开始与 {{ character.name || 'AI' }} 对话吧</div>
          <div class="empty-desc">发送一条消息开启你们的故事 ✨</div>
        </div>
      </div>

      <footer class="input-area">
        <el-input
          ref="inputRef"
          v-model="inputText"
          type="textarea"
          :autosize="{ minRows: 1, maxRows: 4 }"
          resize="none"
          placeholder="输入消息… (Enter 发送)"
          @keydown.enter.prevent="handleSend"
          class="msg-input"
          :disabled="sending"
        />
        <button
          class="send-btn"
          :disabled="sending || !inputText.trim()"
          @click="handleSend"
        >
          <el-icon v-if="!sending"><Promotion /></el-icon>
          <span v-else class="sending-spinner"></span>
        </button>
      </footer>
    </main>

    <teleport to="body">
      <el-dialog
        v-model="dialogVisible"
        :title="editingId ? '编辑 AI 角色' : '创建 AI 角色'"
        width="480px"
        class="character-dialog"
        :close-on-click-modal="false"
      >
        <el-form :model="formData" :rules="formRules" ref="formRef" label-position="top" class="character-form">
          <el-form-item label="角色名称" prop="name">
            <el-input v-model="formData.name" placeholder="给 AI 起一个名字" maxlength="20" show-word-limit />
          </el-form-item>

          <el-form-item label="性别设定" prop="gender">
            <el-radio-group v-model="formData.gender">
              <el-radio value="female">👩 女性</el-radio>
              <el-radio value="male">👨 男性</el-radio>
              <el-radio value="neutral">🧑 中性</el-radio>
            </el-radio-group>
          </el-form-item>

          <el-form-item label="说话语气" prop="tone">
            <el-select v-model="formData.tone" placeholder="选择说话语气">
              <el-option
                v-for="t in toneOptions"
                :key="t"
                :label="t"
                :value="t"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="性格特质" prop="personality">
            <el-select v-model="formData.personality" placeholder="选择性格特质">
              <el-option
                v-for="p in personalityOptions"
                :key="p"
                :label="p"
                :value="p"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="头像 Emoji" prop="avatar">
            <div class="avatar-picker">
              <div class="avatar-preview">{{ formData.avatar }}</div>
              <div class="emoji-grid">
                <button
                  v-for="e in avatarEmojis"
                  :key="e"
                  class="emoji-cell"
                  :class="{ active: formData.avatar === e }"
                  @click="formData.avatar = e"
                >{{ e }}</button>
              </div>
            </div>
          </el-form-item>

          <el-form-item label="角色描述" prop="description">
            <el-input
              v-model="formData.description"
              type="textarea"
              :rows="3"
              placeholder="描述一下 AI 角色的背景故事和人设"
              maxlength="200"
              show-word-limit
            />
          </el-form-item>
        </el-form>

        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="saving" @click="saveCharacterAction">保存</el-button>
        </template>
      </el-dialog>
    </teleport>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import { EditPen, MagicStick, Promotion } from '@element-plus/icons-vue'
import { getCharacter, saveCharacter, getMessages, sendMessage } from '@/api/ai-chat'
import MarkdownIt from 'markdown-it'

// ===== Markdown 渲染：让 AI 回复支持排版（标题/列表/加粗/代码/引用/表格等） =====
// html:false 不信任原始 HTML，避免 XSS；breaks:true 单个换行渲染为 <br>；linkify:true 自动识别链接
const md = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true,
  typographer: true
})
// 所有链接新标签打开，加 noopener 防钓鱼
const defaultLinkOpen = md.renderer.rules.link_open || function (tokens, idx, options, env, self) {
  return self.renderToken(tokens, idx, options)
}
md.renderer.rules.link_open = function (tokens, idx, options, env, self) {
  tokens[idx].attrSet('target', '_blank')
  tokens[idx].attrSet('rel', 'noopener noreferrer')
  return defaultLinkOpen(tokens, idx, options, env, self)
}

function renderContent(text) {
  if (!text) return ''
  return md.render(String(text))
}

const userStore = useUserStore()

const character = reactive({
  id: null,
  name: 'AI 小助手',
  gender: 'female',
  tone: '温柔',
  personality: '活泼开朗',
  avatar: '🌸',
  description: '你好呀，我是一个活泼开朗的 AI 小伙伴，喜欢和你聊天～',
  createdAt: null,
  updatedAt: null
})

const messages = ref([])
const totalCount = ref(0)
const loading = ref(false)
const loadingMore = ref(false)
const sending = ref(false)
const hasMore = ref(true)
const cursor = ref(0)
const pageSize = 20

const inputText = ref('')
const inputRef = ref(null)
const messagesArea = ref(null)

const dialogVisible = ref(false)
const editingId = ref(null)
const saving = ref(false)
const formRef = ref(null)

const formData = reactive({
  name: '',
  gender: 'female',
  tone: '温柔',
  personality: '活泼开朗',
  avatar: '🌸',
  description: ''
})

const formRules = {
  name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  tone: [{ required: true, message: '请选择说话语气', trigger: 'change' }],
  personality: [{ required: true, message: '请选择性格特质', trigger: 'change' }],
  avatar: [{ required: true, message: '请选择头像', trigger: 'change' }]
}

const toneOptions = ['温柔', '活泼', '幽默', '知性', '高冷', '热情', '俏皮', '沉稳']
const personalityOptions = ['活泼开朗', '温柔体贴', '理性冷静', '幽默风趣', '善解人意', '自信大方', '谦逊低调', '热情主动']
const avatarEmojis = ['🌸', '🤖', '🐱', '🦊', '🐻', '🦄', '🌟', '🌈', '💎', '🍓', '🎀', '🌙', '☀️', '⚡', '🔥', '💫']

function formatTime(t) {
  if (!t) return ''
  const d = new Date(t)
  const now = new Date()
  const diff = now - d
  const oneDay = 24 * 60 * 60 * 1000
  if (diff < 60 * 1000) return '刚刚'
  if (diff < oneDay) {
    const h = d.getHours().toString().padStart(2, '0')
    const m = d.getMinutes().toString().padStart(2, '0')
    return `${h}:${m}`
  }
  if (diff < 7 * oneDay) {
    return `${Math.floor(diff / oneDay)} 天前`
  }
  return `${d.getFullYear()}-${(d.getMonth() + 1).toString().padStart(2, '0')}-${d.getDate().toString().padStart(2, '0')}`
}

async function loadCharacter() {
  try {
    const res = await getCharacter()
    if (res) {
      Object.assign(character, {
        id: res.id ?? null,
        name: res.name ?? 'AI 小助手',
        gender: res.gender ?? 'female',
        tone: res.tone ?? '温柔',
        personality: res.personality ?? '活泼开朗',
        avatar: res.avatar ?? '🌸',
        description: res.description ?? '',
        createdAt: res.createdAt ?? null,
        updatedAt: res.updatedAt ?? null
      })
    } else {
      const created = await saveCharacter({
        name: 'AI 小助手',
        gender: 'female',
        tone: '温柔',
        personality: '活泼开朗',
        avatar: '🌸',
        description: '你好呀，我是一个活泼开朗的 AI 小伙伴，喜欢和你聊天～'
      })
      if (created) {
        Object.assign(character, created)
      }
    }
  } catch (e) {
    console.warn('加载角色失败，使用默认角色', e)
  }
}

function openEditDialog() {
  editingId.value = character.id
  Object.assign(formData, {
    name: character.name,
    gender: character.gender,
    tone: character.tone,
    personality: character.personality,
    avatar: character.avatar,
    description: character.description
  })
  dialogVisible.value = true
}

async function saveCharacterAction() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    saving.value = true
    const data = {
      id: editingId.value,
      name: formData.name,
      gender: formData.gender,
      tone: formData.tone,
      personality: formData.personality,
      avatar: formData.avatar,
      description: formData.description
    }
    const res = await saveCharacter(data)
    if (res) {
      Object.assign(character, res)
      ElMessage.success('角色保存成功')
      dialogVisible.value = false
    } else {
      ElMessage.success('保存成功')
      dialogVisible.value = false
    }
  } catch (e) {
    if (e !== false) {
      ElMessage.error('保存失败: ' + (e?.message || '未知错误'))
    }
  } finally {
    saving.value = false
  }
}

async function loadMessages() {
  loading.value = true
  try {
    const res = await getMessages(0, pageSize)
    if (res) {
      const list = res.messages || res.list || []
      messages.value = Array.isArray(list) ? list.map(normalizeMessage) : []
      totalCount.value = res.total ?? messages.value.length
      hasMore.value = res.has_more ?? (messages.value.length < totalCount.value)
      cursor.value = res.next_cursor ?? 0
      scrollToBottom()
    }
  } catch (e) {
    console.warn('加载消息失败', e)
  } finally {
    loading.value = false
  }
}

function normalizeMessage(m) {
  return {
    id: m.id,
    role: m.role || (m.senderType === 'user' ? 'user' : 'assistant'),
    content: m.content || m.message || '',
    createdAt: m.createdAt || m.createTime || m.created_at || Date.now()
  }
}

async function loadMore() {
  if (loadingMore.value || !hasMore.value) return
  loadingMore.value = true
  try {
    const res = await getMessages(cursor.value, pageSize)
    if (res) {
      const list = res.messages || res.list || []
      const newList = Array.isArray(list) ? list.map(normalizeMessage) : []
      messages.value = [...newList, ...messages.value]
      totalCount.value = res.total ?? totalCount.value
      hasMore.value = res.has_more ?? (messages.value.length < totalCount.value)
      cursor.value = res.next_cursor ?? cursor.value
    }
  } catch (e) {
    console.warn('加载更多失败', e)
  } finally {
    loadingMore.value = false
  }
}

function onScroll(e) {
  const el = e.target
  if (el.scrollTop <= 50) {
    loadMore()
  }
}

function scrollToBottom() {
  nextTick(() => {
    const el = messagesArea.value
    if (el) {
      el.scrollTop = el.scrollHeight
    }
  })
}

async function handleSend() {
  const text = inputText.value.trim()
  if (!text || sending.value) return

  const userMsg = {
    id: 'temp-' + Date.now(),
    role: 'user',
    content: text,
    createdAt: Date.now()
  }
  messages.value.push(userMsg)
  inputText.value = ''
  scrollToBottom()

  sending.value = true
  try {
    const typingMsg = {
      id: 'typing-' + Date.now(),
      role: 'assistant',
      content: '',
      createdAt: Date.now(),
      _typing: true
    }
    messages.value.push(typingMsg)

    const res = await sendMessage(text)
    const reply = res?.ai_message?.content || res?.ai_message?.message || (typeof res?.ai_message === 'string' ? res.ai_message : '')

    messages.value = messages.value.filter(m => m.id !== typingMsg.id)

    if (reply) {
      messages.value.push({
        id: 'reply-' + Date.now(),
        role: 'assistant',
        content: reply,
        createdAt: Date.now()
      })
    } else {
      messages.value.push({
        id: 'reply-' + Date.now(),
        role: 'assistant',
        content: '我收到你的消息啦～',
        createdAt: Date.now()
      })
    }
    scrollToBottom()
  } catch (e) {
    messages.value = messages.value.filter(m => !m._typing)
    ElMessage.error('发送失败: ' + (e?.message || '未知错误'))
  } finally {
    sending.value = false
  }
}

onMounted(async () => {
  await loadCharacter()
  await loadMessages()
})
</script>

<style scoped>
.ai-chat-view {
  display: flex;
  gap: 20px;
  height: calc(100vh - 100px);
  padding: 20px;
  background:
    radial-gradient(1100px 700px at 0% 0%, rgba(76,111,255,0.10) 0%, transparent 55%),
    radial-gradient(900px 600px at 100% 100%, rgba(255,122,154,0.10) 0%, transparent 60%),
    linear-gradient(180deg, #F6F8FD 0%, #FBFCFF 100%);
  overflow: hidden;
}

.glass-card {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid #EAEFFB;
  border-radius: 20px;
  box-shadow:
    0 12px 34px -20px rgba(43,62,120,0.28),
    0 2px 8px rgba(76,111,255,0.06),
    inset 0 1px 0 rgba(255,255,255,0.9);
}

.ai-side {
  width: 300px;
  flex-shrink: 0;
  padding: 30px 24px;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  overflow: hidden;
}

.side-decor {
  position: absolute;
  border-radius: 50%;
  filter: blur(40px);
  opacity: 0.22;
  pointer-events: none;
}

.decor-1 {
  width: 180px;
  height: 180px;
  background: linear-gradient(135deg, #6E8CFF, #9B8FF5);
  top: -40px;
  right: -40px;
}

.decor-2 {
  width: 140px;
  height: 140px;
  background: linear-gradient(135deg, #38BDF8, #4C6FFF);
  bottom: -30px;
  left: -30px;
}

.character-avatar-wrap {
  position: relative;
  margin-bottom: 16px;
  z-index: 1;
}

.avatar-ring {
  position: absolute;
  border-radius: 50%;
  border: 2px solid transparent;
}

.avatar-ring--outer {
  width: 100px;
  height: 100px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  border-color: rgba(76, 111, 255, 0.28);
  animation: ringPulse 3s ease-in-out infinite;
}

.avatar-ring--inner {
  width: 80px;
  height: 80px;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  border-color: rgba(124, 110, 240, 0.32);
}

@keyframes ringPulse {
  0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 1; }
  50% { transform: translate(-50%, -50%) scale(1.08); opacity: 0.6; }
}

.character-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6E8CFF 0%, #9B8FF5 50%, #38BDF8 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40px;
  box-shadow:
    0 8px 24px rgba(76, 111, 255, 0.32),
    inset 0 2px 4px rgba(255, 255, 255, 0.35);
  position: relative;
  z-index: 1;
}

.avatar-badge {
  position: absolute;
  bottom: 4px;
  right: 4px;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4C6FFF, #7C6EF0);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  box-shadow: 0 4px 12px rgba(76, 111, 255, 0.35);
  z-index: 2;
}

.character-name {
  font-size: 20px;
  font-weight: 700;
  color: #1F2A44;
  margin-bottom: 12px;
  z-index: 1;
}

.character-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  margin-bottom: 16px;
  z-index: 1;
}

.tag-chip {
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.tag-gender {
  background: linear-gradient(135deg, rgba(124, 110, 240, 0.12), rgba(76, 111, 255, 0.12));
  color: #6D5FD8;
  border: 1px solid rgba(124, 110, 240, 0.22);
}

.tag-tone {
  background: linear-gradient(135deg, rgba(56, 189, 248, 0.14), rgba(76, 111, 255, 0.14));
  color: #2C93BF;
  border: 1px solid rgba(56, 189, 248, 0.28);
}

.tag-personality {
  background: linear-gradient(135deg, rgba(76, 111, 255, 0.12), rgba(124, 110, 240, 0.12));
  color: #5B6FD8;
  border: 1px solid rgba(76, 111, 255, 0.22);
}

.character-desc {
  font-size: 13px;
  color: #5B6580;
  line-height: 1.7;
  text-align: center;
  padding: 0 4px;
  margin-bottom: 20px;
  z-index: 1;
  min-height: 60px;
}

.edit-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 24px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(135deg, #4C6FFF, #7C6EF0);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 6px 18px -8px rgba(76, 111, 255, 0.6);
  margin-bottom: 24px;
  z-index: 1;
}

.edit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px -8px rgba(76, 111, 255, 0.7);
}

.edit-btn:active {
  transform: translateY(0);
}

.side-stats {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: #F6F8FD;
  border-radius: 16px;
  border: 1px solid #EBEFFB;
  margin-top: auto;
  z-index: 1;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 14px;
  font-weight: 700;
  color: #4C6FFF;
  margin-bottom: 2px;
}

.stat-label {
  font-size: 11px;
  color: #8B94AA;
}

.stat-divider {
  width: 1px;
  height: 28px;
  background: linear-gradient(180deg, transparent, rgba(76, 111, 255, 0.3), transparent);
}

.ai-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 28px;
  border-bottom: 1px solid #EDF0F8;
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 20px 20px 0 0;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.chat-title {
  font-size: 18px;
  font-weight: 700;
  color: #1F2A44;
}

.chat-subtitle {
  font-size: 12px;
  color: #8B94AA;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #C4CCE0;
  transition: all 0.3s ease;
}

.status-dot.active {
  background: #35B37E;
  box-shadow: 0 0 8px rgba(53, 179, 126, 0.5);
}

.status-text {
  font-size: 13px;
  color: #8B94AA;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px 28px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  scroll-behavior: smooth;
}

.messages-area::-webkit-scrollbar {
  width: 6px;
}

.messages-area::-webkit-scrollbar-track {
  background: transparent;
}

.messages-area::-webkit-scrollbar-thumb {
  background: rgba(76, 111, 255, 0.25);
  border-radius: 3px;
}

.messages-area::-webkit-scrollbar-thumb:hover {
  background: rgba(76, 111, 255, 0.45);
}

.load-more-tip {
  text-align: center;
  font-size: 12px;
  color: #8B94AA;
  padding: 8px;
}

.load-more-tip.no-more {
  color: #A8B0C0;
}

.msg-row {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  max-width: 80%;
}

.msg-row.mine {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.msg-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6E8CFF, #9B8FF5);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(76, 111, 255, 0.28);
}

.msg-avatar.mine {
  background: linear-gradient(135deg, #38BDF8, #4C6FFF);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
}

.msg-body {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.msg-row.mine .msg-body {
  align-items: flex-end;
}

.bubble {
  padding: 12px 16px;
  border-radius: 18px;
  background: #fff;
  border: 1px solid #EBEFFB;
  color: #1F2A44;
  font-size: 14px;
  line-height: 1.6;
  max-width: 100%;
  word-break: break-word;
  box-shadow: 0 4px 12px rgba(43,62,120,0.06);
}

.bubble.mine {
  background: linear-gradient(135deg, #4C6FFF 0%, #7C6EF0 100%);
  color: #ffffff;
  border: none;
  box-shadow: 0 4px 16px rgba(76, 111, 255, 0.3);
}

/* ===== AI 回复 Markdown 排版样式 ===== */
.bubble.markdown {
  padding: 14px 18px;
  line-height: 1.75;
}

.md-body {
  font-size: 14px;
  color: #1F2A44;
  word-break: break-word;

  /* 段落 */
  p {
    margin: 0 0 10px;
    &:last-child { margin-bottom: 0; }
  }

  /* 标题 */
  h1, h2, h3, h4, h5, h6 {
    margin: 14px 0 8px;
    font-weight: 700;
    line-height: 1.4;
    color: #1F2A44;
    &:first-child { margin-top: 0; }
  }
  h1 { font-size: 19px; }
  h2 {
    font-size: 17px;
    padding-left: 10px;
    border-left: 3px solid #4C6FFF;
  }
  h3 { font-size: 15.5px; color: #3B5BEF; }
  h4, h5, h6 { font-size: 14px; color: #5B6580; }

  /* 加粗 / 斜体 */
  strong { font-weight: 700; color: #2B3A63; }
  em { color: #5B4FD8; font-style: italic; }
  del { color: #A8B0C0; }

  /* 列表 */
  ul, ol {
    margin: 8px 0 10px;
    padding-left: 22px;
  }
  ul { list-style-type: disc; }
  ol { list-style-type: decimal; }
  li {
    margin: 4px 0;
    padding-left: 2px;
    &::marker { color: #4C6FFF; }
    > ul, > ol { margin: 4px 0; }
  }

  /* 行内代码 */
  code {
    background: linear-gradient(135deg, rgba(76,111,255,0.08), rgba(124,110,240,0.08));
    color: #5B4FD8;
    padding: 1px 6px;
    border-radius: 5px;
    font-size: 12.5px;
    font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
    border: 1px solid rgba(124,110,240,0.12);
  }

  /* 代码块 */
  pre {
    background: linear-gradient(135deg, #1E2540 0%, #2A2F52 100%);
    color: #E8ECFF;
    padding: 14px 16px;
    border-radius: 12px;
    overflow-x: auto;
    margin: 10px 0;
    line-height: 1.6;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);
    code {
      background: transparent;
      color: inherit;
      padding: 0;
      border: none;
      font-size: 12.5px;
    }
  }

  /* 引用 */
  blockquote {
    margin: 10px 0;
    padding: 8px 14px;
    border-left: 3px solid #8B7CF6;
    background: linear-gradient(135deg, rgba(139,124,246,0.08), rgba(76,111,255,0.05));
    border-radius: 0 8px 8px 0;
    color: #5B6580;
    p { margin: 0; }
  }

  /* 链接 */
  a {
    color: #4C6FFF;
    text-decoration: none;
    border-bottom: 1px dashed rgba(76,111,255,0.4);
    &:hover { color: #3B5BEF; border-bottom-style: solid; }
  }

  /* 分割线 */
  hr {
    border: none;
    border-top: 1px solid #EBEFFB;
    margin: 14px 0;
  }

  /* 表格 */
  table {
    border-collapse: collapse;
    margin: 10px 0;
    width: 100%;
    font-size: 13px;
    th, td {
      border: 1px solid #E4E9F5;
      padding: 6px 10px;
      text-align: left;
    }
    th {
      background: linear-gradient(135deg, rgba(76,111,255,0.08), rgba(139,124,246,0.08));
      color: #3B5BEF;
      font-weight: 600;
    }
    tr:nth-child(even) td { background: rgba(246,248,253,0.7); }
  }

  /* 图片 */
  img {
    max-width: 100%;
    border-radius: 8px;
    margin: 6px 0;
  }
}

.bubble.typing {
  padding: 14px 18px;
  display: flex;
  align-items: center;
}

.typing-dots {
  display: flex;
  gap: 4px;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #6E8CFF;
  animation: typingBounce 1.4s infinite ease-in-out both;
}

.typing-dots span:nth-child(1) { animation-delay: -0.32s; }
.typing-dots span:nth-child(2) { animation-delay: -0.16s; }

@keyframes typingBounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.msg-time {
  font-size: 11px;
  color: #A8B0C0;
  padding: 0 4px;
}

.msg-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #8B94AA;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-title {
  font-size: 16px;
  font-weight: 600;
  color: #5B6580;
  margin-bottom: 8px;
}

.empty-desc {
  font-size: 13px;
}

.input-area {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 16px 28px 20px;
  border-top: 1px solid #EDF0F8;
  background: rgba(255, 255, 255, 0.75);
  border-radius: 0 0 20px 20px;
}

.msg-input {
  flex: 1;
}

.msg-input :deep(.el-textarea__inner) {
  background: #fff !important;
  border: 1px solid #E4E9F5;
  border-radius: 14px;
  padding: 12px 16px;
  font-size: 14px;
  line-height: 1.6;
  resize: none;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(43,62,120,0.04);
  color: #1F2A44;
}

.msg-input :deep(.el-textarea__inner::placeholder) {
  color: #A8B0C0;
}

.msg-input :deep(.el-textarea__inner:focus) {
  border-color: #4C6FFF;
  box-shadow: 0 0 0 3px rgba(76, 111, 255, 0.12);
}

.send-btn {
  width: 44px;
  height: 44px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #4C6FFF, #7C6EF0);
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  flex-shrink: 0;
  box-shadow: 0 4px 16px rgba(76, 111, 255, 0.35);
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(76, 111, 255, 0.5);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  box-shadow: none;
}

.sending-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.character-form :deep(.el-form-item__label) {
  font-weight: 600;
  color: #5B6580;
}

.avatar-picker {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.avatar-preview {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #6E8CFF, #9B8FF5);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  flex-shrink: 0;
}

.emoji-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 6px;
  flex: 1;
}

.emoji-cell {
  width: 36px;
  height: 36px;
  border: 2px solid transparent;
  border-radius: 10px;
  background: rgba(76, 111, 255, 0.08);
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.emoji-cell:hover {
  background: rgba(76, 111, 255, 0.16);
  transform: scale(1.1);
}

.emoji-cell.active {
  border-color: #4C6FFF;
  background: linear-gradient(135deg, rgba(76, 111, 255, 0.2), rgba(124, 110, 240, 0.2));
  box-shadow: 0 4px 12px rgba(76, 111, 255, 0.25);
}

/* Dialog 浅色主题 */
:deep(.el-dialog) {
  background: #fff;
  border: 1px solid #EAEFFB;
  color: #1F2A44;
}

:deep(.el-dialog__title) {
  color: #1F2A44;
}

:deep(.el-dialog__headerbtn .el-dialog__close) {
  color: #8B94AA;
}

:deep(.el-form-item) {
  color: #1F2A44;
}

:deep(.el-form-item__label) {
  color: #5B6580 !important;
}

:deep(.el-input__wrapper),
:deep(.el-select__wrapper) {
  background: #fff !important;
  box-shadow: 0 0 0 1px #E4E9F5 inset !important;
}

:deep(.el-textarea__wrapper) {
  background: #fff !important;
  box-shadow: 0 0 0 1px #E4E9F5 inset !important;
  border-radius: 8px !important;
}

:deep(.el-textarea__inner) {
  background: #fff !important;
  color: #1F2A44 !important;
  border: none !important;
  box-shadow: none !important;
}

:deep(.el-input__inner),
:deep(.el-select__selected-item),
:deep(.el-textarea__inner) {
  color: #1F2A44 !important;
}

:deep(.el-input__inner::placeholder),
:deep(.el-textarea__inner::placeholder) {
  color: #A8B0C0 !important;
}

:deep(.el-radio__label) {
  color: #5B6580 !important;
}

:deep(.el-radio__input.is-checked + .el-radio__label) {
  color: #4C6FFF !important;
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #4C6FFF, #7C6EF0) !important;
  border-color: transparent !important;
}

:deep(.el-button:not(.el-button--primary)) {
  background: #fff !important;
  color: #5B6580 !important;
  border-color: #E4E9F5 !important;
}

@media (max-width: 900px) {
  .ai-chat-view {
    flex-direction: column;
    height: auto;
    min-height: calc(100vh - 100px);
  }

  .ai-side {
    width: 100%;
    padding: 20px;
  }

  .side-stats {
    width: 100%;
  }

  .msg-row {
    max-width: 90%;
  }
}

@media (max-width: 600px) {
  .ai-chat-view {
    padding: 12px;
    gap: 12px;
  }

  .messages-area {
    padding: 16px;
  }

  .input-area {
    padding: 12px 16px 16px;
  }

  .emoji-grid {
    grid-template-columns: repeat(6, 1fr);
  }
}

</style>