<template>
  <div ref="stageRef" class="avatar-stage">
    <img v-if="backgroundUrl" class="stage-bg" :src="backgroundUrl" alt="" />
    <canvas ref="canvasRef" class="stage-person"></canvas>
    <div v-if="status !== 'ready'" class="stage-tip">{{ tip }}</div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import mpegts from 'mpegts.js'

const props = defineProps({
  streamUrl: { type: String, default: '' },
  backgroundUrl: { type: String, default: '' },
})
const emit = defineEmits(['ready', 'error'])

const stageRef = ref(null)
const canvasRef = ref(null)
const status = ref('connecting')
const tip = ref('正在接通视频通话…')

let videoEl = null
let player = null
let gl = null
let program = null
let texture = null
let buffer = null
let rafId = 0
let vfcId = 0
let resizeObserver = null
let uniforms = {}

const VERT = `
attribute vec2 a_pos;
varying vec2 v_uv;
void main() {
  v_uv = (a_pos + 1.0) * 0.5;
  gl_Position = vec4(a_pos, 0.0, 1.0);
}
`

const FRAG = `
precision mediump float;
varying vec2 v_uv;
uniform sampler2D u_tex;
uniform vec2 u_scale;
uniform vec2 u_offset;

void main() {
  vec2 uv = (v_uv - u_offset) / u_scale;
  if (uv.x <= 0.002 || uv.x >= 0.998 || uv.y <= 0.002 || uv.y >= 0.998) {
    gl_FragColor = vec4(0.0);
    return;
  }
  vec3 c = texture2D(u_tex, uv).rgb;
  float d = c.g - max(c.r, c.b);
  float alpha = 1.0 - smoothstep(0.05, 0.28, d);
  float spill = max(0.0, d);
  c.g = min(c.g, max(c.r, c.b) + 0.06);
  c.r = min(1.0, c.r + spill * 0.03);
  c.b = min(1.0, c.b + spill * 0.03);
  gl_FragColor = vec4(c, alpha);
}
`

function compile(type, source) {
  const shader = gl.createShader(type)
  gl.shaderSource(shader, source)
  gl.compileShader(shader)
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    throw new Error(gl.getShaderInfoLog(shader) || 'shader compile failed')
  }
  return shader
}

function initGl() {
  const canvas = canvasRef.value
  gl = canvas.getContext('webgl', { alpha: true, premultipliedAlpha: false, antialias: false })
  if (!gl) throw new Error('WebGL 不可用')
  program = gl.createProgram()
  gl.attachShader(program, compile(gl.VERTEX_SHADER, VERT))
  gl.attachShader(program, compile(gl.FRAGMENT_SHADER, FRAG))
  gl.linkProgram(program)
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    throw new Error(gl.getProgramInfoLog(program) || 'program link failed')
  }
  gl.useProgram(program)

  buffer = gl.createBuffer()
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW)
  const loc = gl.getAttribLocation(program, 'a_pos')
  gl.enableVertexAttribArray(loc)
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)

  texture = gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D, texture)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR)
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true)

  uniforms = {
    tex: gl.getUniformLocation(program, 'u_tex'),
    scale: gl.getUniformLocation(program, 'u_scale'),
    offset: gl.getUniformLocation(program, 'u_offset'),
  }
  gl.enable(gl.BLEND)
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
}

function resize() {
  if (!gl || !stageRef.value) return
  const dpr = Math.min(window.devicePixelRatio || 1, 2)
  const w = Math.max(1, Math.round(stageRef.value.clientWidth * dpr))
  const h = Math.max(1, Math.round(stageRef.value.clientHeight * dpr))
  const canvas = canvasRef.value
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w
    canvas.height = h
  }
}

function renderFrame() {
  if (!gl || !videoEl || videoEl.readyState < 2) return
  const vw = videoEl.videoWidth
  const vh = videoEl.videoHeight
  if (!vw || !vh) return
  resize()
  const cw = canvasRef.value.width
  const ch = canvasRef.value.height
  const videoAspect = vw / vh
  const canvasAspect = cw / ch
  let scaleX = 1
  let scaleY = 1
  if (canvasAspect > videoAspect) {
    scaleX = (ch * videoAspect) / cw
  } else {
    scaleY = cw / videoAspect / ch
  }

  gl.viewport(0, 0, cw, ch)
  gl.clearColor(0, 0, 0, 0)
  gl.clear(gl.COLOR_BUFFER_BIT)
  gl.bindTexture(gl.TEXTURE_2D, texture)
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, videoEl)
  gl.uniform1i(uniforms.tex, 0)
  gl.uniform2f(uniforms.scale, scaleX, scaleY)
  gl.uniform2f(uniforms.offset, (1 - scaleX) / 2, (1 - scaleY) / 2)
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
}

function loop() {
  renderFrame()
  schedule()
}

function schedule() {
  if (!videoEl) return
  if (typeof videoEl.requestVideoFrameCallback === 'function') {
    vfcId = videoEl.requestVideoFrameCallback(() => {
      renderFrame()
      schedule()
    })
  } else {
    rafId = requestAnimationFrame(loop)
  }
}

function setFailed(message) {
  status.value = 'error'
  tip.value = message || '视频连接中断'
  emit('error')
}

function startStream() {
  if (!props.streamUrl) {
    setFailed('未配置数字人地址')
    return
  }
  if (!mpegts.isSupported()) {
    setFailed('当前浏览器不支持视频流播放')
    return
  }

  videoEl = document.createElement('video')
  videoEl.muted = true
  videoEl.playsInline = true
  videoEl.preload = 'auto'
  videoEl.style.position = 'fixed'
  videoEl.style.left = '-9999px'
  videoEl.style.width = '1px'
  videoEl.style.height = '1px'
  document.body.appendChild(videoEl)

  player = mpegts.createPlayer(
    { type: 'flv', isLive: true, url: props.streamUrl },
    {
      enableWorker: false,
      enableStashBuffer: false,
      stashInitialSize: 128,
      lazyLoad: false,
      autoCleanupSourceBuffer: true,
      liveBufferLatencyChasing: true,
      liveBufferLatencyMaxLatency: 2.0,
      liveBufferLatencyMinRemain: 0.5,
    }
  )
  player.on(mpegts.Events.ERROR, (type, detail) => {
    console.warn('[avatar] stream error', type, detail)
    setFailed('视频流连接失败')
  })
  player.attachMediaElement(videoEl)
  player.load()

  videoEl.addEventListener('loadedmetadata', () => {
    status.value = 'ready'
    tip.value = ''
    emit('ready')
    schedule()
  })
  videoEl.addEventListener('playing', () => {
    if (status.value === 'connecting') {
      status.value = 'ready'
      emit('ready')
    }
  })
  player.play().catch((err) => {
    console.warn('[avatar] play blocked', err)
  })
}

function enableAudio() {
  if (!videoEl) return
  videoEl.muted = false
  videoEl.play().catch(() => {})
}

function disableAudio() {
  if (videoEl) videoEl.muted = true
}

function destroy() {
  cancelAnimationFrame(rafId)
  if (vfcId && videoEl && typeof videoEl.cancelVideoFrameCallback === 'function') {
    videoEl.cancelVideoFrameCallback(vfcId)
  }
  if (player) {
    try {
      player.pause()
      player.unload()
      player.detachMediaElement()
      player.destroy()
    } catch (e) {
      // ignore
    }
    player = null
  }
  if (videoEl) {
    videoEl.remove()
    videoEl = null
  }
  if (resizeObserver) {
    resizeObserver.disconnect()
    resizeObserver = null
  }
}

onMounted(() => {
  try {
    initGl()
    resizeObserver = new ResizeObserver(() => resize())
    resizeObserver.observe(stageRef.value)
    startStream()
  } catch (e) {
    console.error('[avatar] init failed', e)
    setFailed('数字人画面初始化失败')
  }
})

onBeforeUnmount(destroy)

defineExpose({ enableAudio, disableAudio })
</script>

<style scoped>
.avatar-stage {
  position: fixed;
  inset: 0;
  z-index: 1;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: #000;
}
.stage-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: blur(1px) brightness(0.96);
  transform: scale(1.02);
}
.stage-person {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.stage-tip {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  color: rgba(255, 255, 255, 0.86);
  font-size: 14px;
  letter-spacing: 0.5px;
  padding: 8px 16px;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(8px);
}
</style>
