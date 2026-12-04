import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const AI_BASE_URL = import.meta.env.VITE_AI_BASE_URL || '/ai-chat-api'

const service = axios.create({
  baseURL: AI_BASE_URL,
  timeout: 120000
})

service.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers['satoken'] = token
  }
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

// 流式对话：SSE 逐字回调，便于边收边合成语音
export async function streamChat(content, { onDelta, onDone } = {}) {
  const token = localStorage.getItem('token') || ''
  const res = await fetch(`${AI_BASE_URL}/ai/chat/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', satoken: token },
    body: JSON.stringify({ content })
  })
  if (!res.ok || !res.body) {
    throw new Error(`stream HTTP ${res.status}`)
  }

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
      try {
        evt = JSON.parse(line.slice(5).trim())
      } catch (e) {
        continue
      }
      if (evt.type === 'delta' && onDelta) onDelta(evt.content)
      if (evt.type === 'done' && onDone) onDone(evt.ai_message)
    }
  }
}

// 语音合成：返回音频 Blob（wav/mp3）。响应拦截器已取出 response.data，这里不能再取 .data
export function synthesizeSpeech(text) {
  return service.post('/ai/tts', { text }, { responseType: 'blob' }).then((blob) => {
    if (!blob || !blob.type || !blob.type.startsWith('audio/')) {
      return Promise.reject(new Error('语音合成返回格式异常'))
    }
    return blob
  })
}

async function readError(res, fallback) {
  try {
    const data = await res.json()
    return data.message || fallback
  } catch (e) {
    return fallback
  }
}

// 读取该用户上一次生成的场景；无缓存返回 null
export async function fetchCurrentScene() {
  const token = localStorage.getItem('token') || ''
  const res = await fetch(`${AI_BASE_URL}/ai/scene/current`, {
    headers: { satoken: token }
  })
  if (res.status === 204) return null
  if (!res.ok) throw new Error(await readError(res, '读取场景缓存失败'))
  const blob = await res.blob()
  if (!blob.type.startsWith('image/')) throw new Error('场景缓存格式异常')
  const raw = res.headers.get('X-Scene-Prompt') || ''
  let prompt = ''
  try { prompt = decodeURIComponent(raw) } catch { prompt = raw }
  return { blob, prompt }
}

// AI 生成整屏通话场景：参考人物头像 + 场景提示词，返回图片 Blob
export async function generateScene(prompt, orientation, imageBlob) {
  const token = localStorage.getItem('token') || ''
  const form = new FormData()
  form.append('prompt', prompt)
  form.append('orientation', orientation)
  form.append('image', imageBlob, 'reference.jpg')
  const res = await fetch(`${AI_BASE_URL}/ai/scene`, {
    method: 'POST',
    headers: { satoken: token },
    body: form
  })
  if (!res.ok) throw new Error(await readError(res, '场景生成失败'))
  const blob = await res.blob()
  if (!blob.type.startsWith('image/')) throw new Error('场景生成返回格式异常')
  return blob
}

// ========== 数字人直播模式 ==========

// 云端数字人是否在线，以及 HTTP-FLV 播放地址
export function fetchAvatarStatus() {
  return service.get('/ai/avatar/status').then((r) => r.data)
}

// 把一句回复交给云端数字人播报
export function avatarSay(text, { interrupt = false, voice = '' } = {}) {
  return service.post('/ai/avatar/say', { text, interrupt, voice }).then((r) => r.data)
}

export function avatarInterrupt() {
  return service.post('/ai/avatar/interrupt').then((r) => r.data)
}

export async function fetchAvatarSpeaking() {
  const res = await service.get('/ai/avatar/speaking')
  return !!res.data?.speaking
}

// 读取该用户上一次生成的「无人物」背景图；无缓存返回 null
export async function fetchCurrentBackground() {
  const token = localStorage.getItem('token') || ''
  const res = await fetch(`${AI_BASE_URL}/ai/background/current`, {
    headers: { satoken: token }
  })
  if (res.status === 204) return null
  if (!res.ok) throw new Error(await readError(res, '读取背景缓存失败'))
  const blob = await res.blob()
  if (!blob.type.startsWith('image/')) throw new Error('背景缓存格式异常')
  const raw = res.headers.get('X-Scene-Prompt') || ''
  let prompt = ''
  try { prompt = decodeURIComponent(raw) } catch { prompt = raw }
  return { blob, prompt }
}

// 只生成背景（不含人物），供云端数字人叠加
export async function generateBackground(prompt, orientation) {
  const token = localStorage.getItem('token') || ''
  const form = new FormData()
  form.append('prompt', prompt)
  form.append('orientation', orientation)
  const res = await fetch(`${AI_BASE_URL}/ai/background`, {
    method: 'POST',
    headers: { satoken: token },
    body: form
  })
  if (!res.ok) throw new Error(await readError(res, '背景生成失败'))
  const blob = await res.blob()
  if (!blob.type.startsWith('image/')) throw new Error('背景生成返回格式异常')
  return blob
}