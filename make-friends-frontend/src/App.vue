<template>
  <!-- 全局动态背景（放在最底层，所有页面都会显示） -->
  <div class="app-bg" aria-hidden="true">
    <div class="app-bg__glow">
      <span class="glow glow--1"></span>
      <span class="glow glow--2"></span>
      <span class="glow glow--3"></span>
      <span class="glow glow--4"></span>
      <span class="glow glow--5"></span>
    </div>
    <div class="app-bg__ribbons">
      <span class="ribbon ribbon--1"></span>
      <span class="ribbon ribbon--2"></span>
      <span class="ribbon ribbon--3"></span>
    </div>
    <div class="app-bg__particles">
      <span v-for="p in particles" :key="p.id" class="particle" :style="p.style"></span>
    </div>
    <div class="app-bg__grid"></div>
    <div class="app-bg__noise"></div>
  </div>

  <router-view v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
</template>

<script setup>
import { onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '@/stores/user'
import { heartbeat } from '@/api/user'

// ===== 动态背景：漂浮光点粒子 =====
// 大中小三层光点，随机分布、缓慢上升 + 左右漂移 + 明暗呼吸
const particleColors = [
  'rgba(76,111,255,0.5)',
  'rgba(255,122,154,0.45)',
  'rgba(124,110,240,0.45)',
  'rgba(56,189,248,0.5)'
]
const particles = Array.from({ length: 30 }, (_, i) => {
  const tier = i % 5
  const size = tier === 0 ? 5 + Math.random() * 3 : tier < 3 ? 3 + Math.random() * 2 : 1.5 + Math.random() * 1.5
  const color = particleColors[i % particleColors.length]
  const drift = (Math.random() - 0.5) * 110
  return {
    id: i,
    style: {
      width: `${size}px`,
      height: `${size}px`,
      left: `${Math.random() * 100}%`,
      top: `${Math.random() * 100}%`,
      background: color,
      boxShadow: `0 0 ${size * 5}px ${size * 0.6}px ${color}`,
      animationDelay: `${-(Math.random() * 30)}s`,
      animationDuration: `${18 + Math.random() * 24}s`,
      '--drift': `${drift}px`,
      '--scale': tier === 0 ? 1.4 : 1
    }
  }
})

let timer = null
let backoff = 0  // 连续失败时指数退避，避免把后端打挂，也避免 Nginx 触发连接关闭
let failCount = 0

async function tickHeartbeat() {
  const userStore = useUserStore()
  // 登录态缺失：暂停调度（等用户登录成功后路由切换会重新触发，这里只清退避）
  if (!userStore.token) {
    failCount = 0
    backoff = 0
    return
  }
  // 浏览器离线：跳过本轮不发请求
  if (typeof navigator !== 'undefined' && navigator.onLine === false) return
  // 连续失败退避：1 次失败→隔 1 轮，2 次→隔 3 轮，3 次+→隔 7 轮（约 2~4 分钟）再试
  if (backoff > 0) {
    backoff -= 1
    return
  }
  try {
    await heartbeat()
    failCount = 0
    backoff = 0
  } catch (e) {
    failCount += 1
    if (failCount >= 3) backoff = 7
    else if (failCount === 2) backoff = 3
    else backoff = 1
    // 完全静默，不弹 toast —— 心跳失败本身不需要打扰用户
  }
}

function onWindowClose() {
  const token = localStorage.getItem('token')
  if (!token) return
  try {
    // 使用同步 XHR 保证关闭前能发出去（通知后端把我置为离线）
    const xhr = new XMLHttpRequest()
    xhr.open('POST', '/api/auth/logout', false)
    xhr.setRequestHeader('satoken', token)
    xhr.setRequestHeader('Content-Type', 'application/json')
    xhr.send()
  } catch (e) {
    // 静默
  }
}

onMounted(() => {
  // 启动时立刻心跳一次
  tickHeartbeat()
  // 30 秒一次（心跳超时判定=60 秒，留余量）
  timer = setInterval(tickHeartbeat, 30 * 1000)
  // 关闭 / 刷新 / 切到后台 都通知离线
  window.addEventListener('beforeunload', onWindowClose)
  window.addEventListener('pagehide', onWindowClose)
})

onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
  timer = null
  window.removeEventListener('beforeunload', onWindowClose)
  window.removeEventListener('pagehide', onWindowClose)
})
</script>

<style lang="scss">
/* ============================================================
   Meeture · Global Design Tokens
   统一浅色校园风：晴朗蓝 + 珊瑚粉 + 柔光玻璃态
   （全站唯一色板，所有页面统一引用这些变量）
   ============================================================ */
:root {
  /* 主色：晴朗蓝 + 珊瑚粉 */
  --meeture-primary:      #4C6FFF;
  --meeture-primary-dark: #3B5BEF;
  --meeture-primary-light:#6E8CFF;
  --meeture-accent:       #38BDF8;
  --meeture-violet:       #7C6EF0;
  --meeture-pink:         #FF7A9A;
  --meeture-green:        #35B37E;
  --meeture-gradient: linear-gradient(135deg, #4C6FFF 0%, #6E8CFF 44%, #8B7CF6 70%, #FF7A9A 100%);
  --meeture-gradient-soft: linear-gradient(135deg, rgba(76,111,255,0.14) 0%, rgba(139,124,246,0.16) 55%, rgba(255,122,154,0.14) 100%);

  /* 背景：浅色云雾 */
  --meeture-bg:       #F6F8FD;
  --meeture-bg-2:     #FFFFFF;
  --meeture-bg-3:     #EEF2FC;
  --meeture-surface:  rgba(255,255,255,0.78);
  --meeture-surface-2:rgba(255,255,255,0.94);
  --meeture-border:   rgba(76,111,255,0.10);
  --meeture-border-hi:rgba(76,111,255,0.32);

  /* 文字层级：深色（浅底深字） */
  --meeture-text-1:   #1F2A44;
  --meeture-text-2:   #5B6580;
  --meeture-text-3:   #8B94AA;
  --meeture-text-4:   #A8B0C0;

  /* 玻璃态：浅色磨砂 */
  --glass-bg:   rgba(255,255,255,0.72);
  --glass-bg-2: rgba(255,255,255,0.88);
  --glass-br:   rgba(76,111,255,0.10);
  --glass-blur: saturate(140%) blur(18px);

  /* 阴影：柔和蓝灰 */
  --meeture-shadow:   0 14px 36px -18px rgba(43,62,120,0.30);
  --meeture-shadow-sm:0 4px 14px -6px rgba(43,62,120,0.18);

  /* 动画曲线 */
  --meeture-ease: cubic-bezier(0.22, 1, 0.36, 1);
  --meeture-dur:  320ms;

  /* 字体 */
  --meeture-font:         "Inter","SF Pro Display","PingFang SC","Microsoft YaHei",system-ui,sans-serif;
  --meeture-font-display: "Space Grotesk","SF Pro Display","PingFang SC",sans-serif;
}
/* 玻璃态快捷类 */
.glass { background: var(--glass-bg); border: 1px solid var(--glass-br); -webkit-backdrop-filter: var(--glass-blur); backdrop-filter: var(--glass-blur); }
/* 文字渐变工具类 */
.text-meeture-gradient { background: var(--meeture-gradient); -webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-fill-color: transparent; }

#app {
  min-height: 100vh;
  position: relative;
  z-index: 1;
}

/* ========== 全局动态背景（放在 #app 之前，所有页面可见） ==========
   设计：清晨薄雾中的极光绸带 —— 冷白底 + 有机光晕 + 丝绸光带 + 星尘光点
   层次：柔雾底 → 有机光晕 → 丝绸光带 → 点阵 → 漂浮光点 → 噪点
   全部低频动画 + transform/opacity，兼顾流畅与性能 */
.app-bg {
  position: fixed;
  inset: 0;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
  /* 通透冷白雾底，四角极淡晕染，中心留白突出内容 */
  background:
    radial-gradient(1100px 720px at 82% 2%, rgba(139,124,246,0.11) 0%, transparent 60%),
    radial-gradient(900px 720px at 4% 10%, rgba(76,111,255,0.10) 0%, transparent 58%),
    radial-gradient(1000px 820px at 96% 88%, rgba(255,122,154,0.10) 0%, transparent 60%),
    radial-gradient(980px 760px at 12% 100%, rgba(56,189,248,0.09) 0%, transparent 58%),
    linear-gradient(180deg, #F7F9FF 0%, #FCFDFF 46%, #F5F8FE 100%);

  /* 有机光晕：5 团柔光用不规则形状 + 呼吸缩放，自然流动 */
  &__glow {
    position: absolute;
    inset: 0;
    filter: blur(60px);
    .glow {
      position: absolute;
      border-radius: 50%;
      will-change: transform, opacity;
      animation: glow-breathe 24s ease-in-out infinite alternate;
    }
    .glow--1 {
      width: 620px; height: 560px;
      left: -180px; top: -160px;
      border-radius: 58% 42% 55% 45% / 48% 55% 45% 52%;
      background: radial-gradient(circle at 42% 42%, rgba(76,111,255,0.30) 0%, rgba(110,140,255,0.16) 46%, transparent 72%);
      animation-duration: 27s;
    }
    .glow--2 {
      width: 560px; height: 600px;
      right: -160px; top: -8%;
      border-radius: 46% 54% 42% 58% / 55% 44% 56% 45%;
      background: radial-gradient(circle at 55% 40%, rgba(139,124,246,0.26) 0%, rgba(255,122,154,0.16) 50%, transparent 72%);
      animation-duration: 33s; animation-direction: alternate-reverse; animation-delay: -9s;
    }
    .glow--3 {
      width: 680px; height: 520px;
      left: 20%; bottom: -240px;
      border-radius: 52% 48% 60% 40% / 44% 58% 42% 56%;
      background: radial-gradient(circle at 50% 55%, rgba(124,110,240,0.22) 0%, rgba(76,111,255,0.13) 48%, transparent 72%);
      animation-duration: 30s; animation-delay: -16s;
    }
    .glow--4 {
      width: 460px; height: 460px;
      right: 6%; bottom: 2%;
      border-radius: 60% 40% 48% 52% / 50% 60% 40% 50%;
      background: radial-gradient(circle, rgba(56,189,248,0.20) 0%, rgba(110,140,255,0.12) 52%, transparent 72%);
      animation-duration: 25s; animation-direction: alternate-reverse; animation-delay: -6s;
    }
    .glow--5 {
      width: 420px; height: 420px;
      left: 8%; top: 40%;
      border-radius: 44% 56% 52% 48% / 58% 42% 55% 45%;
      background: radial-gradient(circle, rgba(255,122,154,0.16) 0%, rgba(139,124,246,0.12) 50%, transparent 72%);
      animation-duration: 36s; animation-delay: -21s;
    }
  }
  @keyframes glow-breathe {
    0%   { transform: translate3d(0, 0, 0) scale(1) rotate(0deg); }
    50%  { transform: translate3d(60px, 40px, 0) scale(1.12) rotate(8deg); }
    100% { transform: translate3d(-46px, -34px, 0) scale(0.92) rotate(-6deg); }
  }

  /* 丝绸光带：几道柔光斜掠过屏幕，比极光更克制精致 */
  &__ribbons {
    position: absolute;
    inset: 0;
    .ribbon {
      position: absolute;
      border-radius: 50%;
      filter: blur(28px);
      will-change: transform, opacity;
      animation: ribbon-drift 22s ease-in-out infinite alternate;
    }
    .ribbon--1 {
      width: 150%; height: 320px;
      left: -30%; top: 12%;
      background: linear-gradient(100deg, transparent 8%, rgba(255,255,255,0.55) 34%, rgba(139,124,246,0.10) 50%, rgba(255,255,255,0.55) 66%, transparent 92%);
      transform: rotate(-8deg);
      opacity: 0.65;
    }
    .ribbon--2 {
      width: 140%; height: 280px;
      left: -24%; top: 58%;
      background: linear-gradient(100deg, transparent 10%, rgba(255,255,255,0.42) 38%, rgba(76,111,255,0.08) 52%, rgba(255,255,255,0.42) 70%, transparent 90%);
      transform: rotate(-6deg);
      opacity: 0.55; animation-duration: 28s; animation-direction: alternate-reverse; animation-delay: -12s;
    }
    .ribbon--3 {
      width: 120%; height: 220px;
      left: -10%; top: 34%;
      background: linear-gradient(100deg, transparent 12%, rgba(255,255,255,0.38) 40%, rgba(255,122,154,0.07) 54%, rgba(255,255,255,0.38) 72%, transparent 88%);
      transform: rotate(-10deg);
      opacity: 0.5; animation-duration: 34s; animation-delay: -20s;
    }
  }
  @keyframes ribbon-drift {
    0%   { transform: translate3d(-4%, 0, 0) rotate(-8deg); }
    100% { transform: translate3d(6%, 26px, 0) rotate(-4deg); }
  }

  /* 细腻点阵网格，缓慢漂移 */
  &__grid {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(rgba(76,111,255,0.13) 1px, transparent 1px);
    background-size: 30px 30px, 30px 30px;
    mask-image: radial-gradient(ellipse at 50% 30%, #000 0%, #000 32%, transparent 78%);
    -webkit-mask-image: radial-gradient(ellipse at 50% 30%, #000 0%, #000 32%, transparent 78%);
    animation: starfield-drift 90s linear infinite;
    opacity: 0.5;
  }
  @keyframes starfield-drift {
    from { background-position: 0 0; }
    to   { background-position: 120px 240px; }
  }

  /* 漂浮星尘光点：缓缓上升 + 左右漂移 + 明暗呼吸 */
  &__particles {
    position: absolute;
    inset: 0;
    .particle {
      position: absolute;
      border-radius: 50%;
      opacity: 0;
      will-change: transform, opacity;
      animation-name: particle-float;
      animation-timing-function: ease-in-out;
      animation-iteration-count: infinite;
    }
  }
  @keyframes particle-float {
    0%   { transform: translate3d(0, 26px, 0) scale(0.4); opacity: 0; }
    20%  { opacity: 0.85; }
    50%  { transform: translate3d(var(--drift), -80px, 0) scale(calc(1.1 * var(--scale))); opacity: 0.55; }
    80%  { opacity: 0.35; }
    100% { transform: translate3d(calc(var(--drift) * -0.4), -180px, 0) scale(0.35); opacity: 0; }
  }

  /* 颗粒噪点：增加质感 */
  &__noise {
    position: absolute;
    inset: 0;
    opacity: 0.028;
    mix-blend-mode: multiply;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)' opacity='0.7'/></svg>");
  }
}

/* 尊重系统「减少动态效果」偏好：关闭背景动画 */
@media (prefers-reduced-motion: reduce) {
  .app-bg *, .app-bg { animation: none !important; }
}
</style>
