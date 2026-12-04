<template>
  <!-- 全局动态科技感背景（放在最顶层，所有页面都会显示） -->
  <div class="app-bg" aria-hidden="true">
    <div class="app-bg__grid"></div>
    <div class="app-bg__blob app-bg__blob--blue1"></div>
    <div class="app-bg__blob app-bg__blob--pink1"></div>
    <div class="app-bg__blob app-bg__blob--blue2"></div>
    <div class="app-bg__blob app-bg__blob--pink2"></div>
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
   深夜科技感配色 Nocturne Blue + Neon Aurora · 顺滑玻璃态
   ============================================================ */
:root {
  /* 主色：霓虹极光 */
  --meeture-primary:  #3B82F6;
  --meeture-accent:   #06B6D4;
  --meeture-violet:   #8B5CF6;
  --meeture-pink:     #EC4899;
  --meeture-gradient: linear-gradient(135deg, #06B6D4 0%, #3B82F6 35%, #8B5CF6 70%, #EC4899 100%);
  --meeture-gradient-soft: linear-gradient(135deg, rgba(6,182,212,0.22) 0%, rgba(139,92,246,0.24) 55%, rgba(236,72,153,0.22) 100%);

  /* 背景：夜间奏蓝 */
  --meeture-bg:       #0B1020;
  --meeture-bg-2:     #0F172A;
  --meeture-bg-3:     #1E293B;
  --meeture-surface:  rgba(255,255,255,0.04);
  --meeture-surface-2:rgba(255,255,255,0.06);
  --meeture-border:   rgba(255,255,255,0.09);
  --meeture-border-hi:rgba(6,182,212,0.35);

  /* 文字层级 */
  --meeture-text-1:   #F8FAFC;
  --meeture-text-2:   #CBD5E1;
  --meeture-text-3:   #94A3B8;
  --meeture-text-4:   #64748B;

  /* 玻璃态 */
  --glass-bg:   rgba(15, 23, 42, 0.55);
  --glass-bg-2: rgba(15, 23, 42, 0.72);
  --glass-br:   rgba(255,255,255,0.08);
  --glass-blur: saturate(160%) blur(24px);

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

/* ========== 全局动态科技感背景（放在 #app 之前，所有页面可见） ========== */
.app-bg {
  position: fixed;
  inset: 0;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
  /* 夜间奏蓝 + 三个霓虹极光放射斑 */
  background:
    radial-gradient(1200px 700px at 82% -8%, rgba(236,72,153,0.20) 0%, transparent 62%),
    radial-gradient(1000px 800px at -10% 22%, rgba(6,182,212,0.18) 0%, transparent 55%),
    radial-gradient(900px 900px at 50% 112%, rgba(139,92,246,0.22) 0%, transparent 62%),
    linear-gradient(180deg, #0B1020 0%, #0F172A 45%, #12122a 100%);

  /* 星座星图：点状星点 + 细辅助线，缓慢漂移 */
  &__grid {
    position: absolute;
    inset: 0;
    background-image:
      radial-gradient(rgba(148,163,184,0.32) 1px, transparent 1px),
      radial-gradient(rgba(56,189,248,0.22) 1px, transparent 1px),
      linear-gradient(rgba(148,163,184,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148,163,184,0.06) 1px, transparent 1px);
    background-size: 120px 120px, 67px 67px, 56px 56px, 56px 56px;
    background-position: 0 0, 34px 23px, 0 0, 0 0;
    mask-image: radial-gradient(ellipse at 50% 20%, #000 0%, #000 45%, transparent 88%);
    -webkit-mask-image: radial-gradient(ellipse at 50% 20%, #000 0%, #000 45%, transparent 88%);
    animation: starfield-drift 80s linear infinite;
  }
  @keyframes starfield-drift {
    from { background-position: 0 0, 34px 23px, 0 0, 0 0; }
    to   { background-position: 240px 480px, 168px 292px, 112px 224px, 112px 224px; }
  }

  /* 4 个流动极光斑 */
  &__blob {
    position: absolute;
    width: 480px;
    height: 480px;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.55;
    animation: app-blob-drift 22s ease-in-out infinite;
    will-change: transform;

    &--blue1 {
      left: -160px; top: -120px;
      background: radial-gradient(circle, rgba(34,211,238,0.55) 0%, rgba(59,130,246,0.48) 45%, transparent 72%);
      animation-duration: 28s;
    }
    &--pink1 {
      right: -120px; top: 8%;
      background: radial-gradient(circle, rgba(236,72,153,0.50) 0%, rgba(139,92,246,0.45) 45%, transparent 72%);
      animation-duration: 34s; animation-direction: reverse; animation-delay: -6s;
    }
    &--blue2 {
      right: -160px; bottom: -220px;
      background: radial-gradient(circle, rgba(99,102,241,0.55) 0%, rgba(59,130,246,0.45) 45%, transparent 72%);
      animation-duration: 26s; animation-delay: -14s;
    }
    &--pink2 {
      left: -140px; bottom: -160px;
      background: radial-gradient(circle, rgba(236,72,153,0.45) 0%, rgba(6,182,212,0.45) 45%, transparent 72%);
      animation-duration: 30s; animation-direction: reverse; animation-delay: -4s;
    }
  }

  /* 颗粒噪点：增加质感 */
  &__noise {
    position: absolute;
    inset: 0;
    opacity: 0.05;
    mix-blend-mode: overlay;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)' opacity='0.7'/></svg>");
  }
}

@keyframes app-blob-drift {
  0%   { transform: translate(0, 0) scale(1); }
  33%  { transform: translate(60px, 50px) scale(1.06); }
  66%  { transform: translate(-40px, -30px) scale(0.96); }
  100% { transform: translate(0, 0) scale(1); }
}
</style>
