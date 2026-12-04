<template>
  <div class="call-page">
    <AiAvatarStream
      v-if="avatarOnline && streamUrl"
      :key="streamUrl"
      ref="avatarRef"
      :stream-url="streamUrl"
      :background-url="backgroundUrl"
    />
    <div
      v-else
      class="scene"
      :class="{ ready: sceneUrl, 'is-speaking': speaking }"
      :style="sceneStyle"
    ></div>
    <div class="scene-shade"></div>

    <div v-if="sceneLoading && !stageReady" class="scene-status">
      <span class="scene-spinner"></span>
      <p class="scene-status-title">{{ avatarOnline ? '正在生成通话背景…' : '正在生成你的通话场景…' }}</p>
      <p class="scene-status-sub">
        {{ avatarOnline ? '人物由云端实时合成，背景约 10–30 秒' : '人物与背景一起生成，约 10–30 秒' }}
      </p>
    </div>
    <div v-else-if="sceneError && !stageReady" class="scene-status">
      <p class="scene-status-title">场景生成失败</p>
      <p class="scene-status-sub">{{ sceneError }}</p>
    </div>

    <header class="call-top">
      <button class="top-btn" type="button" title="返回" @click="hangUp">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <div class="call-meta">
        <div class="call-name">{{ character.name || 'AI 伙伴' }}</div>
        <div class="call-status">
          <span class="dot" :class="{ live: !busy && !speaking }"></span>
          {{ statusText }} · {{ durationText }}
        </div>
      </div>
      <button class="top-btn" type="button" title="换场景" @click="openBgSheet">
        <el-icon><Picture /></el-icon>
      </button>
      <span class="ai-tag" :class="{ busy: sceneLoading }">{{ sceneLoading ? '生成中…' : (avatarOnline ? '实时数字人' : 'AI 生成') }}</span>
    </header>

    <main class="call-stage">
      <div class="caption">
        <div class="caption-user" v-if="lastUserText">你说：{{ lastUserText }}</div>
        <div class="caption-ai" v-if="lastReply">{{ lastReply }}</div>
        <div class="caption-hint" v-else-if="!busy">按住下方按钮和我说话，或点击键盘输入</div>
      </div>

      <div class="sound-wave" v-if="speaking">
        <span v-for="i in 5" :key="i" :style="{ animationDelay: i * 0.12 + 's' }"></span>
      </div>
    </main>

    <footer class="call-controls">
      <button class="ctrl ctrl--ghost" type="button" title="文字输入" @click="toggleKeyboard">
        <el-icon><EditPen /></el-icon>
      </button>

      <button
        class="ctrl ctrl--talk"
        :class="{ active: listening }"
        type="button"
        @pointerdown.prevent="startTalk"
        @pointerup.prevent="stopTalk"
        @pointercancel="stopTalk"
        @pointerleave="listening && stopTalk()"
        @contextmenu.prevent
      >
        <span class="talk-ripple" v-if="listening"></span>
        {{ listening ? '松开发送' : '按住说话' }}
      </button>

      <button class="ctrl ctrl--hangup" type="button" @click="hangUp">
        <el-icon><SwitchButton /></el-icon>
      </button>
    </footer>

    <transition name="sheet">
      <div class="bg-sheet" v-if="bgSheetOpen">
        <div class="sheet-head">
          <span class="sheet-title">AI 换场景</span>
          <button class="sheet-close" type="button" @click="bgSheetOpen = false">
            <el-icon><Close /></el-icon>
          </button>
        </div>
        <div class="bg-chips">
          <button
            v-for="p in bgPresets"
            :key="p.label"
            class="chip"
            type="button"
            :disabled="sceneLoading"
            @click="pickPreset(p.prompt)"
          >
            {{ p.label }}
          </button>
        </div>
        <div class="bg-row">
          <input
            v-model="bgPrompt"
            class="text-input"
            type="text"
            placeholder="描述你想要的场景，如：海边黄昏，暖光，虚化"
            @keyup.enter="generateBg"
          />
          <button class="send-btn" type="button" :disabled="!bgPrompt.trim() || sceneLoading" @click="generateBg">
            {{ sceneLoading ? '生成中' : '生成' }}
          </button>
        </div>
        <div class="bg-foot">
          <span class="bg-tip">{{ avatarOnline ? '只生成背景，人物实时合成；下次进入仍会保留' : '人物与背景一起生成，约 10–30 秒；下次进入仍会保留' }}</span>
          <button v-if="stageReady" class="bg-reset" type="button" @click="clearBackground">恢复默认</button>
        </div>
      </div>
    </transition>

    <transition name="sheet">
      <div class="text-sheet" v-if="keyboardOpen">
        <input
          v-model="inputText"
          class="text-input"
          type="text"
          placeholder="输入你想说的话…"
          @keyup.enter="submitText"
        />
        <button class="send-btn" type="button" :disabled="!inputText.trim() || aiOccupied" @click="submitText">
          发送
        </button>
      </div>
    </transition>

    <audio ref="audioEl" preload="auto" />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, EditPen, SwitchButton, Picture, Close } from '@element-plus/icons-vue'
import {
  getCharacter,
  streamChat,
  synthesizeSpeech,
  generateScene,
  fetchCurrentScene,
  fetchAvatarStatus,
  avatarSay,
  avatarInterrupt,
  fetchAvatarSpeaking,
  fetchCurrentBackground,
  generateBackground
} from '@/api/ai-chat'
import AiAvatarStream from '@/components/AiAvatarStream.vue'
import defaultPortrait from '@/assets/ai-portrait-default.jpg'

const router = useRouter()

const BG_PROMPT_KEY = 'ai-call-bg-prompt'
const DEFAULT_BG_PROMPT = '夜晚城市天台，远处霓虹灯光，轻微虚化，电影感冷暖对比'

const character = reactive({ name: 'AI 伙伴', gender: 'female', tone: '温柔', avatar: '' })
const portraitUrl = computed(() => {
  const a = (character.avatar || '').trim()
  const isUrl = /^(http|https|data:|\/api\/files)/.test(a)
  return isUrl ? a : defaultPortrait
})

const audioEl = ref(null)
const speaking = ref(false)
const listening = ref(false)
const busy = ref(false)
const keyboardOpen = ref(false)
const inputText = ref('')
const lastUserText = ref('')
const lastReply = ref('')
// 已排队但还没播完的句子数，避免 AI 还在播报时用户又按下说话
const speechPending = ref(0)
// 通话画面：人物与背景一体化生成的整屏场景
const sceneUrl = ref('')
const sceneLoading = ref(false)
const sceneError = ref('')
const bgPrompt = ref('')
const bgSheetOpen = ref(false)

// 数字人直播模式（云端实时人物 + 本地背景图）
const avatarOnline = ref(false)
const streamUrl = ref('')
const backgroundUrl = ref('')
const avatarRef = ref(null)
const stageReady = computed(() => (avatarOnline.value ? !!backgroundUrl.value : !!sceneUrl.value))

// 人物参考图与请求序号
let referenceBlob = null
let sceneRequestSeq = 0

const bgPresets = [
  { label: '夜晚天台', prompt: '夜晚城市天台，远处霓虹灯光，轻微虚化，电影感冷暖对比' },
  { label: '海边黄昏', prompt: '海边黄昏，金色落日，海面波光，画面柔和温暖' },
  { label: '咖啡馆窗边', prompt: '午后咖啡馆靠窗位置，阳光斜射，木质桌面，浅景深' },
  { label: '樱花庭院', prompt: '春日樱花庭院，淡粉色花瓣，柔和自然光，背景虚化' }
]

const sceneStyle = computed(() => (sceneUrl.value ? { backgroundImage: `url("${sceneUrl.value}")` } : {}))

const seconds = ref(0)
let timerId = null
const durationText = computed(() => {
  const m = String(Math.floor(seconds.value / 60)).padStart(2, '0')
  const s = String(seconds.value % 60).padStart(2, '0')
  return `${m}:${s}`
})
const statusText = computed(() => {
  if (listening.value) return '正在听你说'
  if (speaking.value || speechPending.value > 0) return '正在说'
  if (busy.value) return '正在想'
  return '通话中'
})

const aiOccupied = computed(() => busy.value || speaking.value || speechPending.value > 0)

let recognition = null
let finalTranscript = ''
let audioUnlocked = false

// 在用户手势里先播放一段静音，拿到音频播放权限，避免异步合成语音后被浏览器拦截
function unlockAudio() {
  // 直播流的音频也必须在用户手势里打开，否则浏览器会静音
  if (avatarRef.value) avatarRef.value.enableAudio()
  const audio = audioEl.value
  if (audioUnlocked || !audio) return
  audioUnlocked = true
  audio.src = 'data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA='
  audio.play().catch(() => {})
}

function createRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SR) return false
  recognition = new SR()
  recognition.lang = 'zh-CN'
  recognition.interimResults = true
  recognition.continuous = false
  recognition.onresult = (event) => {
    let text = ''
    for (let i = 0; i < event.results.length; i++) text += event.results[i][0].transcript
    finalTranscript = text.trim()
  }
  recognition.onerror = (event) => {
    listening.value = false
    if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
      ElMessage.warning('麦克风被拒绝，已切换到文字输入')
    } else {
      ElMessage.warning('语音识别不可用，已切换到文字输入')
    }
    keyboardOpen.value = true
  }
  recognition.onend = () => {
    listening.value = false
    const text = finalTranscript
    finalTranscript = ''
    if (text) sendTurn(text)
  }
  return true
}

function startTalk() {
  if (busy.value) return
  if (speaking.value || speechPending.value > 0) {
    // 本地 TTS 不能打断；数字人模式支持抢话，先让云端立刻闭嘴
    if (!avatarOnline.value) return
    speaking.value = false
    speechPending.value = 0
    stopSpeakingPoll()
    avatarInterrupt().catch(() => {})
  }
  unlockAudio()
  if (!recognition) {
    keyboardOpen.value = true
    ElMessage.info('当前浏览器不支持语音识别，请先用文字聊天')
    return
  }
  finalTranscript = ''
  try {
    recognition.start()
    listening.value = true
  } catch (e) {
    listening.value = false
  }
}

function stopTalk() {
  if (!recognition) return
  try {
    recognition.stop()
  } catch (e) {
    /* 已停止 */
  }
}

function toggleKeyboard() {
  unlockAudio()
  keyboardOpen.value = !keyboardOpen.value
}

function submitText() {
  const text = inputText.value.trim()
  if (!text || aiOccupied.value) return
  unlockAudio()
  inputText.value = ''
  keyboardOpen.value = false
  sendTurn(text)
}

let sentenceBuffer = ''
let playChain = Promise.resolve()

// 数字人模式下轮询云端是否在说话，用来驱动字幕/波纹与「正在说」状态
let speakPollTimer = null
let speakPollTicks = 0

function stopSpeakingPoll() {
  if (speakPollTimer) {
    clearInterval(speakPollTimer)
    speakPollTimer = null
  }
}

function startSpeakingPoll() {
  if (speakPollTimer) return
  speakPollTicks = 0
  speakPollTimer = setInterval(async () => {
    speakPollTicks += 1
    let active = false
    try {
      active = await fetchAvatarSpeaking()
    } catch (e) {
      active = false
    }
    if (active) {
      speaking.value = true
      speakPollTicks = 0
    } else if (speakPollTicks > 8) {
      speaking.value = false
      stopSpeakingPoll()
    }
  }, 600)
}

// 模型偶尔会在回复里写「（俏皮地眨眨眼）」这类动作旁白，朗读前去掉，字幕仍完整保留
const STAGE_DIRECTION = /（[^）]*）|\([^)]*\)|【[^】]*】|\[[^\]]*\]/g

// 合成并发进行，播放按顺序排队：首句一合成完就能出声，不用等整段回复
function enqueueSpeech(sentence) {
  const text = sentence.replace(STAGE_DIRECTION, '').replace(/\s+/g, ' ').trim()
  if (text.length < 2) return

  // 数字人模式：整句交给云端，音画一同从直播流出来，本地不再播音频
  if (avatarOnline.value) {
    speechPending.value += 1
    speaking.value = true
    avatarSay(text)
      .catch(() => {})
      .finally(() => { speechPending.value -= 1 })
    startSpeakingPoll()
    return
  }

  speechPending.value += 1
  const audioPromise = synthesizeSpeech(text)
  playChain = playChain
    .then(() => audioPromise)
    .then((blob) => playBlob(blob))
    .catch(() => {})
    .finally(() => { speechPending.value -= 1 })
}

function playBlob(blob) {
  return new Promise((resolve) => {
    const audio = audioEl.value
    if (!audio) return resolve()
    const url = URL.createObjectURL(blob)
    audio.src = url
    speaking.value = true
    const finish = () => {
      speaking.value = false
      URL.revokeObjectURL(url)
      audio.onended = null
      audio.onerror = null
      resolve()
    }
    audio.onended = finish
    audio.onerror = finish
    audio.play().catch(finish)
  })
}

// 按句切分，边收边合成；首句过长时提前在逗号处断开，尽快出声
function flushSentences(final) {
  let idx = -1
  while ((idx = sentenceBuffer.search(/[。！？!?；;\n]/)) >= 0) {
    const sentence = sentenceBuffer.slice(0, idx + 1)
    sentenceBuffer = sentenceBuffer.slice(idx + 1)
    enqueueSpeech(sentence)
  }
  // 还没有句末标点但已攒够一定长度，就在最近的逗号处断句，缩短首句等待
  if (sentenceBuffer.length >= 14) {
    const softIdx = Math.max(
      sentenceBuffer.lastIndexOf('，'),
      sentenceBuffer.lastIndexOf('、'),
      sentenceBuffer.lastIndexOf('：'),
      sentenceBuffer.lastIndexOf(',')
    )
    if (softIdx >= 6) {
      enqueueSpeech(sentenceBuffer.slice(0, softIdx + 1))
      sentenceBuffer = sentenceBuffer.slice(softIdx + 1)
    }
  }
  if (final) {
    const rest = sentenceBuffer
    sentenceBuffer = ''
    enqueueSpeech(rest)
  }
}

async function sendTurn(text) {
  if (aiOccupied.value) return
  busy.value = true
  lastUserText.value = text
  lastReply.value = ''
  sentenceBuffer = ''
  try {
    await streamChat(text, {
      onDelta: (chunk) => {
        lastReply.value += chunk
        sentenceBuffer += chunk
        flushSentences(false)
      },
      onDone: () => flushSentences(true)
    })
    flushSentences(true)
  } catch (e) {
    ElMessage.warning('语音对话失败，请稍后再试')
  } finally {
    busy.value = false
  }
}

function openBgSheet() {
  bgSheetOpen.value = true
  keyboardOpen.value = false
  if (!bgPrompt.value) bgPrompt.value = localStorage.getItem(BG_PROMPT_KEY) || DEFAULT_BG_PROMPT
}

function detectOrientation() {
  const ratio = window.innerWidth / Math.max(window.innerHeight, 1)
  if (ratio >= 1.2) return 'landscape'
  if (ratio <= 0.85) return 'portrait'
  return 'square'
}

function setSceneBlob(blob) {
  if (sceneUrl.value) URL.revokeObjectURL(sceneUrl.value)
  sceneUrl.value = URL.createObjectURL(blob)
}

function setBackgroundBlob(blob) {
  if (backgroundUrl.value) URL.revokeObjectURL(backgroundUrl.value)
  backgroundUrl.value = URL.createObjectURL(blob)
}

async function getReferenceBlob() {
  if (referenceBlob) return referenceBlob
  const res = await fetch(portraitUrl.value)
  if (!res.ok) throw new Error('读取人物形象失败')
  referenceBlob = await res.blob()
  return referenceBlob
}

// 生成整屏场景：人物与背景一次生成；同一提示词命中后端缓存时秒开
async function loadScene(prompt, { silent = false } = {}) {
  const text = (prompt || '').trim()
  if (!text) return false
  const seq = ++sceneRequestSeq
  sceneLoading.value = true
  sceneError.value = ''
  const orientation = detectOrientation()
  try {
    if (avatarOnline.value) {
      const blob = await generateBackground(text, orientation)
      if (seq !== sceneRequestSeq) return false
      setBackgroundBlob(blob)
    } else {
      const reference = await getReferenceBlob()
      const blob = await generateScene(text, orientation, reference)
      if (seq !== sceneRequestSeq) return false
      setSceneBlob(blob)
    }
    bgPrompt.value = text
    localStorage.setItem(BG_PROMPT_KEY, text)
    return true
  } catch (e) {
    if (seq !== sceneRequestSeq) return false
    sceneError.value = e.message || '场景生成失败'
    if (silent) console.warn('[call] 场景生成失败：', sceneError.value)
    else ElMessage.error(sceneError.value)
    return false
  } finally {
    if (seq === sceneRequestSeq) sceneLoading.value = false
  }
}

async function generateBg() {
  const prompt = bgPrompt.value.trim()
  if (!prompt || sceneLoading.value) return
  if (await loadScene(prompt)) bgSheetOpen.value = false
}

function pickPreset(prompt) {
  bgPrompt.value = prompt
  generateBg()
}

async function clearBackground() {
  bgPrompt.value = DEFAULT_BG_PROMPT
  await loadScene(DEFAULT_BG_PROMPT)
}

// 优先读取该用户上一次生成的场景：进入通话直接显示，不再自动生图
async function loadCachedScene() {
  try {
    const cached = await fetchCurrentScene()
    if (!cached) return false
    setSceneBlob(cached.blob)
    const prompt = cached.prompt || (localStorage.getItem(BG_PROMPT_KEY) || '').trim()
    if (prompt) {
      bgPrompt.value = prompt
      localStorage.setItem(BG_PROMPT_KEY, prompt)
    }
    return true
  } catch (e) {
    console.warn('[call] 读取场景缓存失败：', e.message)
    return false
  }
}

// 数字人模式：读取该用户上一次生成的「无人物」背景
async function loadCachedBackground() {
  try {
    const cached = await fetchCurrentBackground()
    if (!cached) return false
    setBackgroundBlob(cached.blob)
    const prompt = cached.prompt || (localStorage.getItem(BG_PROMPT_KEY) || '').trim()
    if (prompt) {
      bgPrompt.value = prompt
      localStorage.setItem(BG_PROMPT_KEY, prompt)
    }
    return true
  } catch (e) {
    console.warn('[call] 读取背景缓存失败：', e.message)
    return false
  }
}

// 进入页面时先问数字人是否在线，再读缓存；都没有才生成一次
async function initScene() {
  try {
    const st = await fetchAvatarStatus()
    const url = (st && (st.streamUrl || st.stream_url)) || ''
    if (st && st.enabled && st.online && url) {
      avatarOnline.value = true
      streamUrl.value = url
    }
  } catch (e) {
    console.warn('[call] 数字人状态查询失败：', e.message)
  }

  if (avatarOnline.value) {
    if (await loadCachedBackground()) return
    const saved = (localStorage.getItem(BG_PROMPT_KEY) || '').trim()
    bgPrompt.value = saved || DEFAULT_BG_PROMPT
    await loadScene(bgPrompt.value, { silent: !saved })
    return
  }

  if (await loadCachedScene()) return
  const saved = (localStorage.getItem(BG_PROMPT_KEY) || '').trim()
  bgPrompt.value = saved || DEFAULT_BG_PROMPT
  await loadScene(bgPrompt.value, { silent: !saved })
}

async function initCharacter() {
  try {
    const res = await getCharacter()
    if (res && res.id) {
      character.name = res.name || character.name
      character.gender = res.gender || character.gender
      character.tone = res.tone || character.tone
      character.avatar = res.avatar || ''
    }
  } catch (e) {
    /* 无角色时使用默认形象 */
  }
  await initScene()
}

function hangUp() {
  router.push('/ai-chat')
}

onMounted(async () => {
  createRecognition()
  timerId = setInterval(() => { seconds.value += 1 }, 1000)
  await initCharacter()
})

onBeforeUnmount(() => {
  if (timerId) clearInterval(timerId)
  stopSpeakingPoll()
  sceneRequestSeq += 1
  if (avatarOnline.value) avatarInterrupt().catch(() => {})
  if (recognition) {
    try { recognition.abort() } catch (e) { /* ignore */ }
  }
  if (audioEl.value) {
    audioEl.value.pause()
    audioEl.value.src = ''
  }
  if (sceneUrl.value) URL.revokeObjectURL(sceneUrl.value)
  if (backgroundUrl.value) URL.revokeObjectURL(backgroundUrl.value)
})
</script>

<style scoped>
.call-page {
  position: relative;
  width: 100%;
  height: 100vh;
  height: 100dvh;
  overflow: hidden;
  background: #0a0a12;
  color: #fff;
  font-family: inherit;
}

/* 人物与背景一体生成的整屏场景：cover 铺满，不留黑边 */
.scene {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(120% 80% at 50% 0%, rgba(120, 92, 255, 0.32), transparent 62%),
    radial-gradient(90% 70% at 10% 100%, rgba(255, 92, 168, 0.22), transparent 60%),
    linear-gradient(180deg, #0b0b16 0%, #07070d 100%);
  background-size: cover;
  background-position: center center;
  background-repeat: no-repeat;
  transition: filter 0.4s ease;
}

.scene.ready {
  background-size: cover;
}

.scene.is-speaking {
  filter: brightness(1.05) saturate(1.04);
}

.scene-shade {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
  background: linear-gradient(
    180deg,
    rgba(4, 4, 10, 0.45) 0%,
    rgba(4, 4, 10, 0.08) 22%,
    transparent 48%,
    rgba(4, 4, 10, 0.42) 80%,
    rgba(4, 4, 10, 0.7) 100%
  );
}

.scene-status {
  position: absolute;
  inset: 0;
  z-index: 3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 24px;
  text-align: center;
  pointer-events: none;
}

.scene-spinner {
  width: 28px;
  height: 28px;
  margin-bottom: 4px;
  border: 2px solid rgba(255, 255, 255, 0.18);
  border-top-color: rgba(190, 160, 255, 0.95);
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}

.scene-status-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.9);
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.7);
}

.scene-status-sub {
  max-width: 88vw;
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
  color: rgba(255, 255, 255, 0.55);
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.7);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.call-top {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 4;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  padding-top: max(14px, env(safe-area-inset-top));
  background: linear-gradient(180deg, rgba(4, 4, 10, 0.5), transparent);
}

.top-btn {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
  cursor: pointer;
  backdrop-filter: blur(8px);
}

.call-meta {
  flex: 1;
  min-width: 0;
}

.call-name {
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.02em;
  text-shadow: 0 1px 10px rgba(0, 0, 0, 0.6);
}

.call-status {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 3px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.7);
  text-shadow: 0 1px 8px rgba(0, 0, 0, 0.6);
}

.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.35);
}

.dot.live {
  background: #44e08a;
  box-shadow: 0 0 8px rgba(68, 224, 138, 0.8);
}

.ai-tag {
  padding: 3px 8px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 999px;
  font-size: 10px;
  letter-spacing: 0.08em;
  color: rgba(255, 255, 255, 0.72);
  background: rgba(0, 0, 0, 0.18);
}

.ai-tag.busy {
  border-color: rgba(168, 130, 255, 0.5);
  color: rgba(210, 190, 255, 0.95);
  animation: tag-pulse 1.4s ease-in-out infinite;
}

.call-stage {
  position: absolute;
  inset: 0;
  z-index: 3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  padding: 0 16px 116px;
  pointer-events: none;
}

.caption {
  width: min(88vw, 520px);
  text-align: center;
}

.caption-user {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
  margin-bottom: 6px;
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.8);
}

.caption-ai {
  font-size: 15px;
  line-height: 1.6;
  color: rgba(255, 255, 255, 0.95);
  text-shadow: 0 2px 16px rgba(0, 0, 0, 0.85);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.caption-hint {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  text-shadow: 0 2px 12px rgba(0, 0, 0, 0.8);
}

.sound-wave {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 18px;
  margin-top: 10px;
}

.sound-wave span {
  width: 3px;
  border-radius: 2px;
  background: rgba(190, 160, 255, 0.9);
  animation: wave 0.9s ease-in-out infinite;
}

.call-controls {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 4;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 16px 20px calc(22px + env(safe-area-inset-bottom));
  background: linear-gradient(180deg, transparent, rgba(4, 4, 10, 0.55));
}

.ctrl {
  display: grid;
  place-items: center;
  border: none;
  border-radius: 50%;
  cursor: pointer;
  color: #fff;
  font-family: inherit;
  transition: transform 0.18s ease, background 0.18s ease;
}

.ctrl--ghost {
  width: 48px;
  height: 48px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.14);
  backdrop-filter: blur(10px);
}

.ctrl--talk {
  position: relative;
  width: min(52vw, 210px);
  height: 54px;
  border-radius: 999px;
  background: linear-gradient(135deg, #8a6bff, #ff6fa5);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.04em;
  box-shadow: 0 12px 30px rgba(138, 107, 255, 0.35);
  user-select: none;
  -webkit-user-select: none;
  touch-action: none;
}

.ctrl--talk.active {
  transform: scale(0.97);
  background: linear-gradient(135deg, #44e08a, #2bb673);
}

.talk-ripple {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  border: 2px solid rgba(68, 224, 138, 0.6);
  animation: ripple 1.4s ease-out infinite;
}

.ctrl--hangup {
  width: 48px;
  height: 48px;
  background: #e5484d;
  box-shadow: 0 10px 24px rgba(229, 72, 77, 0.35);
}

.text-sheet,
.bg-sheet {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 6;
  background: rgba(16, 16, 26, 0.96);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(14px);
}

.text-sheet {
  display: flex;
  gap: 10px;
  padding: 10px 16px calc(16px + env(safe-area-inset-bottom));
}

.bg-sheet {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 14px 16px calc(16px + env(safe-area-inset-bottom));
  border-radius: 18px 18px 0 0;
}

.sheet-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.sheet-title {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.sheet-close {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.7);
  cursor: pointer;
}

.bg-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.chip {
  padding: 6px 12px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.06);
  color: rgba(255, 255, 255, 0.82);
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
}

.chip:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.bg-row {
  display: flex;
  gap: 10px;
}

.bg-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.bg-tip {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.42);
}

.bg-reset {
  border: none;
  background: none;
  color: rgba(255, 255, 255, 0.55);
  font-size: 11px;
  font-family: inherit;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 2px;
}

.text-input {
  flex: 1;
  height: 42px;
  padding: 0 14px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  background: rgba(255, 255, 255, 0.06);
  color: #fff;
  font-size: 14px;
  font-family: inherit;
  outline: none;
}

.text-input::placeholder {
  color: rgba(255, 255, 255, 0.38);
}

.text-input:focus {
  border-color: rgba(168, 130, 255, 0.55);
}

.send-btn {
  width: 64px;
  height: 42px;
  border: none;
  border-radius: 999px;
  background: linear-gradient(135deg, #8a6bff, #ff6fa5);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: inherit;
}

.send-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.sheet-enter-active,
.sheet-leave-active {
  transition: transform 0.22s ease, opacity 0.22s ease;
}

.sheet-enter-from,
.sheet-leave-to {
  transform: translateY(12px);
  opacity: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@keyframes tag-pulse {
  0%, 100% { opacity: 0.65; }
  50% { opacity: 1; }
}

@keyframes wave {
  0%, 100% { height: 5px; }
  50% { height: 18px; }
}

@keyframes ripple {
  0% { transform: scale(1); opacity: 0.8; }
  100% { transform: scale(1.12); opacity: 0; }
}

@media (max-height: 700px) {
  .call-stage { padding-bottom: 104px; }
  .caption-ai { -webkit-line-clamp: 2; }
  .call-controls { padding-top: 10px; padding-bottom: calc(14px + env(safe-area-inset-bottom)); }
}

@media (prefers-reduced-motion: reduce) {
  .scene-spinner,
  .ai-tag.busy,
  .sound-wave span,
  .talk-ripple {
    animation: none !important;
  }
}
</style>
