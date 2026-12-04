<template>
  <div class="main-layout">
    <!-- 顶部导航栏（毛玻璃）-->
    <header class="navbar">
      <div class="nav-inner">
        <div class="logo" @click="router.push('/home')">
          <!-- Meeture 波形 Logo: M + 连接波(同频相遇) -->
          <span class="logo-mark" aria-hidden="true">
            <svg viewBox="0 0 36 36" width="32" height="32" fill="none" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <linearGradient id="meetureLogoGrad" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
                  <stop offset="0%" stop-color="#06B6D4"/>
                  <stop offset="50%" stop-color="#8B5CF6"/>
                  <stop offset="100%" stop-color="#EC4899"/>
                </linearGradient>
              </defs>
              <rect x="1.5" y="1.5" width="33" height="33" rx="10" fill="url(#meetureLogoGrad)" opacity="0.18"/>
              <path d="M8 26 V11 L13.5 22 L18 11 L22.5 22 L28 11 V26" stroke="url(#meetureLogoGrad)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M6.5 30.2 C 12 25.8, 15 34.4, 20 30.2 C 24.5 26, 27.5 34.4, 31 30.2" stroke="url(#meetureLogoGrad)" stroke-width="1.6" stroke-linecap="round" fill="none"/>
            </svg>
          </span>
          <span class="logo-text">
            <span class="lt">M</span><span class="lt">e</span><span class="lt">e</span><span class="lt">t</span><span class="lt">u</span><span class="lt">r</span><span class="lt">e</span>
          </span>
        </div>

        <nav class="menu">
          <router-link to="/home" class="menu-item" :class="{ active: isActive('/home') }">
            <el-icon><House /></el-icon><span>首页</span>
          </router-link>
          <router-link to="/dynamic" class="menu-item" :class="{ active: isActive('/dynamic') }">
            <el-icon><PictureRounded /></el-icon><span>动态</span>
          </router-link>
          <router-link to="/chat" class="menu-item" :class="{ active: isActive('/chat') }">
            <el-icon><ChatDotRound /></el-icon>
            <span>消息</span>
            <span class="badge" v-if="unread > 0">{{ unread > 99 ? '99+' : unread }}</span>
          </router-link>
          <router-link to="/ai-chat" class="menu-item" :class="{ active: isActive('/ai-chat') }">
            <el-icon><MagicStick /></el-icon><span>AI伙伴</span>
          </router-link>
          <router-link to="/match" class="menu-item" :class="{ active: isActive('/match') }">
            <el-icon><Connection /></el-icon><span>匹配</span>
          </router-link>
          <router-link to="/profile" class="menu-item" :class="{ active: isActive('/profile') }">
            <el-icon><User /></el-icon><span>我的</span>
          </router-link>
        </nav>

        <div class="nav-right">
          <button class="pub-btn" @click="router.push('/dynamic/publish')">
            <el-icon><Plus /></el-icon><span>发布</span>
          </button>
          <el-dropdown trigger="click" @command="onCommand">
            <div class="avatar-wrap">
              <el-avatar :size="38" :src="avatarUrl" />
              <span class="nick">{{ userStore.nickname }}</span>
              <el-icon class="caret"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User /></el-icon>我的主页</el-dropdown-item>
                <el-dropdown-item command="edit"><el-icon><Edit /></el-icon>编辑资料</el-dropdown-item>
                <el-dropdown-item command="match"><el-icon><Connection /></el-icon>我的匹配</el-dropdown-item>
                <el-dropdown-item divided command="logout" style="color:#f43f5e">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </header>

    <!-- 内容区 -->
    <main class="content">
      <router-view v-slot="{ Component }">
        <transition name="slide-up" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  House, PictureRounded, ChatDotRound, Connection, User,
  ArrowDown, Edit, SwitchButton, Plus, MagicStick
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { resolveAvatar } from '@/utils/format'
import { getUnreadCount } from '@/api/chat'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const unread = ref(0)

const avatarUrl = computed(() => resolveAvatar(userStore.userInfo && userStore.userInfo.avatar, userStore.nickname))

function isActive(path) {
  if (path === '/home') return route.path === '/home' || route.path === '/'
  if (path === '/ai-chat') return route.path === '/ai-chat'
  return route.path.startsWith(path)
}

async function fetchUnread() {
  if (!userStore.isLogin) return
  try {
    const res = await getUnreadCount()
    unread.value = res.data || res || 0
  } catch (e) {
    // 忽略
  }
}

function onCommand(cmd) {
  if (cmd === 'profile') router.push('/profile')
  else if (cmd === 'edit') router.push('/profile/edit')
  else if (cmd === 'match') router.push('/match')
  else if (cmd === 'logout') doLogout()
}

async function doLogout() {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      type: 'warning',
      confirmButtonText: '退出',
      cancelButtonText: '取消'
    })
    await userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch (e) {
    // 取消
  }
}

onMounted(() => {
  if (!userStore.userInfo && userStore.isLogin) {
    userStore.fetchUserInfo()
  }
  fetchUnread()
  // 每 30 秒刷新未读数
  setInterval(fetchUnread, 30000)
})
</script>

<style lang="scss" scoped>
.main-layout {
  min-height: 100vh;
  position: relative;
  z-index: 1;
  background: transparent;
}

/* ==================== 导航栏 ==================== */
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(11, 16, 32, 0.58);
  backdrop-filter: saturate(180%) blur(26px);
  -webkit-backdrop-filter: saturate(180%) blur(26px);
  border-bottom: 1px solid rgba(148,163,184,0.08);
  transition: box-shadow 0.35s var(--meeture-ease), background-color 0.35s var(--meeture-ease);
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.05),
    0 10px 30px -14px rgba(6,182,212,0.22),
    0 4px 16px -10px rgba(236,72,153,0.18);
}

.nav-inner {
  max-width: 1200px;
  margin: 0 auto;
  height: 60px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  gap: 32px;
}

/* ===== Logo ===== */
.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  flex-shrink: 0;
  transition: transform 0.32s var(--meeture-ease);
  &:hover { transform: translateX(2px) scale(1.015); }

  .logo-mark {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 6px 16px rgba(6,182,212,0.32));
    animation: meeture-logo-pulse 4.4s ease-in-out infinite;
  }

  &:hover .logo-mark { animation-play-state: paused; }

  .logo-text {
    font-family: var(--meeture-font-display);
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.3px;
    display: inline-flex;

    .lt {
      background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 35%, #8B5CF6 70%, #EC4899 100%);
      background-size: 300% 300%;
      -webkit-background-clip: text; background-clip: text;
      color: transparent;
      animation: meeture-shimmer 6s ease-in-out infinite;
    }
    .lt:nth-child(2) { animation-delay: -0.2s; }
    .lt:nth-child(3) { animation-delay: -0.4s; }
    .lt:nth-child(4) { animation-delay: -0.6s; }
    .lt:nth-child(5) { animation-delay: -0.8s; }
    .lt:nth-child(6) { animation-delay: -1.0s; }
    .lt:nth-child(7) { animation-delay: -1.2s; }
  }
}

@keyframes meeture-logo-pulse {
  0%, 100% { filter: drop-shadow(0 6px 16px rgba(6,182,212,0.32)); }
  50%      { filter: drop-shadow(0 6px 22px rgba(236,72,153,0.46)); }
}

@keyframes meeture-shimmer {
  0%, 100% { background-position: 0% 50%; }
  50%      { background-position: 100% 50%; }
}

/* ===== 菜单 ===== */
.menu {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 5px;
  background: rgba(255,255,255,0.02);
  border: 1px solid var(--meeture-border);
  border-radius: 16px;
}

.menu-item {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 11px;
  font-size: 14px;
  font-weight: 500;
  color: var(--meeture-text-2);
  cursor: pointer;
  transition: all 0.28s var(--meeture-ease);

  .el-icon { font-size: 17px; }

  &:hover {
    background: rgba(6,182,212,0.10);
    color: #67E8F9;
    transform: translateY(-1px);
  }

  &.active {
    color: #F1F5F9;
    font-weight: 600;
    background: linear-gradient(135deg, rgba(6,182,212,0.22) 0%, rgba(139,92,246,0.22) 60%, rgba(236,72,153,0.20) 100%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.08), 0 4px 14px -4px rgba(6,182,212,0.28);

    &::after {
      content: '';
      position: absolute;
      bottom: -6px;
      left: 50%;
      transform: translateX(-50%);
      width: 14px;
      height: 2.5px;
      border-radius: 2px;
      background: var(--meeture-gradient);
      box-shadow: 0 0 10px rgba(139,92,246,0.6);
    }
  }

  .badge {
    position: absolute;
    top: 2px;
    right: 6px;
    min-width: 16px;
    height: 16px;
    padding: 0 4px;
    border-radius: 999px;
    background: #f43f5e;
    color: #fff;
    font-size: 10px;
    line-height: 16px;
    text-align: center;
    font-weight: 700;
    border: 1.5px solid rgba(255,255,255,0.2);
  }
}

/* ===== 右侧区域 ===== */
.nav-right {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.pub-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 8px 18px;
  border-radius: 999px;
  background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 40%, #8B5CF6 75%, #EC4899 100%);
  background-size: 200% 200%;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  box-shadow: 0 8px 22px -8px rgba(6,182,212,0.48), 0 6px 18px -6px rgba(236,72,153,0.32);
  transition: all 0.32s var(--meeture-ease);
  animation: pub-btn-pan 8s ease-in-out infinite;

  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 26px -10px rgba(6,182,212,0.58), 0 8px 22px -8px rgba(236,72,153,0.42);
  }

  .el-icon { font-size: 15px; }
}

@keyframes pub-btn-pan {
  0%, 100% { background-position: 0% 50%; }
  50%      { background-position: 100% 50%; }
}

.avatar-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 3px 10px 3px 3px;
  border-radius: 999px;
  transition: background 0.2s;

  &:hover {
    background: rgba(6,182,212,0.10);
  }

  .nick {
    font-size: 13px;
    font-weight: 600;
    color: var(--meeture-text-1);
    max-width: 80px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .caret {
    font-size: 12px;
    color: var(--meeture-text-3);
  }
}

.content {
  min-height: calc(100vh - 60px);
}

/* ==================== 响应式 ==================== */
@media (max-width: 1023px) {
  .nav-inner {
    max-width: 100%;
    padding: 0 16px;
    gap: 16px;
  }
  .logo .logo-text { font-size: 16px; }
  .menu { gap: 0; }
  .menu-item {
    padding: 8px 12px;
    font-size: 13px;
  }
  .pub-btn { padding: 6px 12px; font-size: 12px; }
  .pub-btn span { display: none; }
  .avatar-wrap .nick { display: none; }
}

@media (max-width: 767px) {
  .nav-inner {
    height: 52px;
    padding: 0 10px;
    gap: 4px;
  }
  .logo { gap: 4px; }
  .logo .logo-mark { width: 28px; height: 28px; font-size: 14px; border-radius: 8px; }
  .logo .logo-text { font-size: 15px; }

  .menu { justify-content: flex-start; overflow-x: auto; scrollbar-width: none; }
  .menu::-webkit-scrollbar { display: none; }
  .menu-item {
    padding: 7px 10px;
    font-size: 0;
    gap: 0;
    .el-icon { font-size: 18px; }
    span:not(.badge) { display: none; }
    .badge { right: 2px; top: 0; }

    &.active::after { display: none; }
    &.active { background: rgba(91, 141, 239, 0.1); border-radius: 8px; }
  }

  .pub-btn {
    padding: 6px 10px;
    .el-icon { font-size: 16px; }
  }
  .avatar-wrap { padding: 3px; }
  .content { min-height: calc(100vh - 52px); }
}

@media (max-width: 479px) {
  .nav-inner { padding: 0 8px; gap: 2px; }
  .logo .logo-text { display: none; }
  .menu-item { padding: 7px 8px; }
  .pub-btn { padding: 5px 8px; }
}
</style>
