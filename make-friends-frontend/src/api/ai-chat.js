import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const AI_BASE_URL = import.meta.env.VITE_AI_BASE_URL || '/ai-chat-api'

const service = axios.create({
  baseURL: AI_BASE_URL,
  timeout: 300000
})

service.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers['satoken'] = token
  return config
})

service.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res.code !== undefined && res.code !== 0 && res.code !== 200) {
      ElMessage.error(res.message || '请求失败')
      if (res.code === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        router.push('/login')
      }
      return Promise.reject(new Error(res.message || 'Error'))
    }
    return res
  },
  (error) => {
    const status = error.response?.status
    if (status === 401) {
      ElMessage.error('登录已过期，请重新登录')
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      router.push('/login')
    } else if (status === 500) {
      ElMessage.error('AI服务暂时不可用，请稍后再试')
    } else {
      ElMessage.error(error.message || '网络异常')
    }
    return Promise.reject(error)
  }
)

export function getCharacter() {
  return service.get('/ai/character').then(r => r.data)
}

export function saveCharacter(data) {
  return service.post('/ai/character', data).then(r => r.data)
}

export function getMessages(cursor = 0, limit = 20) {
  return service.get('/ai/chat/messages', { params: { cursor, limit } }).then(r => r.data)
}

export function sendMessage(content) {
  return service.post('/ai/chat/send', { content }).then(r => r.data)
}

// SSE 流式对话：逐字回调，便于边收边显示
export async function streamChat(content, { onDelta, onDone } = {}) {
  const token = localStorage.getItem('token') || ''
  const res = await fetch(`${AI_BASE_URL}/ai/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', satoken: token },
    body: JSON.stringify({ content })
  })
  if (!res.ok || !res.body) throw new Error(`stream HTTP ${res.status}`)

  const reader = res.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    let idx
    while ((idx = buffer.indexOf('\n\n')) >= 0) {
      const chunk = buffer.slice(0, idx)
      buffer = buffer.slice(idx + 2)
      const line = chunk.split('\n').find((l) => l.startsWith('data:'))
      if (!line) continue
      let evt
      try { evt = JSON.parse(line.slice(5).trim()) } catch (e) { continue }
      if (evt.type === 'delta' && onDelta) onDelta(evt.content)
      if (evt.type === 'done' && onDone) onDone(evt.ai_message)
    }
  }
}
