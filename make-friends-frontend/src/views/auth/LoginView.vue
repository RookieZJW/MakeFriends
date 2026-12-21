<template>
  <div class="login-page">
    <!-- 登录卡片（背景透出 App.vue 的全局动态背景） -->
    <div class="login-card">
      <div class="brand">
        <div class="brand-logo" aria-hidden="true">
          <svg viewBox="0 0 36 36" width="38" height="38" fill="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <linearGradient id="meetureLoginGrad" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stop-color="#38BDF8"/>
                <stop offset="50%" stop-color="#7C6EF0"/>
                <stop offset="100%" stop-color="#FF7A9A"/>
              </linearGradient>
            </defs>
            <path d="M8 26 V11 L13.5 22 L18 11 L22.5 22 L28 11 V26" stroke="url(#meetureLoginGrad)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M6.5 30.2 C 12 25.8, 15 34.4, 20 30.2 C 24.5 26, 27.5 34.4, 31 30.2" stroke="url(#meetureLoginGrad)" stroke-width="1.6" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <h1 class="brand-title gradient-text">Meeture</h1>
        <p class="brand-sub">Meet your future · 遇见未来的相遇</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" size="large" @submit.prevent="onLogin">
        <el-form-item prop="phone">
          <el-input
            v-model="form.phone"
            placeholder="请输入手机号"
            :prefix-icon="Iphone"
            maxlength="11"
          />
        </el-form-item>

        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            :type="showPwd ? 'text' : 'password'"
            placeholder="请输入密码"
            :prefix-icon="Lock"
          >
            <template #suffix>
              <el-icon class="pwd-toggle" @click="showPwd = !showPwd">
                <View v-if="showPwd" />
                <Hide v-else />
              </el-icon>
            </template>
          </el-input>
        </el-form-item>

        <div class="extra-line">
          <el-checkbox v-model="remember">记住我</el-checkbox>
          <a class="forget" @click="ElMessage.info('请联系管理员重置密码')">忘记密码？</a>
        </div>

        <button class="login-btn" :class="{ loading }" @click="onLogin" :disabled="loading">
          <span v-if="!loading">登 录</span>
          <span v-else class="loader"></span>
        </button>
      </el-form>

      <div class="divider"><span>或</span></div>

      <div class="bottom-link">
        还没有账号？<router-link to="/register" class="link">去注册 →</router-link>
      </div>
    </div>

    <p class="copyright">© 2026 Meeture · Meet your future</p>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Iphone, Lock, View, Hide } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const formRef = ref(null)
const showPwd = ref(false)
const loading = ref(false)
const remember = ref(true)

const form = reactive({
  phone: '',
  password: ''
})

const rules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度 6-20 位', trigger: 'blur' }
  ]
}

async function onLogin() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch (e) {
    return
  }
  loading.value = true
  try {
    await userStore.login({ phone: form.phone, password: form.password })
    await userStore.fetchUserInfo()
    ElMessage.success('登录成功，欢迎回来！')
    const redirect = route.query.redirect || '/home'
    router.push(redirect)
  } catch (e) {
    // 错误已由拦截器处理
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  /* 背景透明：透出 App.vue 的全局动态背景，保持全站视觉统一 */
  background: transparent;
  overflow: hidden;
  padding: 20px;
}

.login-card {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 420px;
  background: rgba(255, 255, 255, 0.94);
  -webkit-backdrop-filter: saturate(160%) blur(22px);
  backdrop-filter: saturate(160%) blur(22px);
  border: 1px solid #EDF0F8;
  border-radius: 24px;
  padding: 44px 40px 36px;
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.9),
    0 30px 70px -24px rgba(76, 111, 255,0.24),
    0 18px 44px -18px rgba(255, 122, 154,0.22);
  animation: cardIn 0.7s cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes cardIn {
  from {
    opacity: 0;
    transform: translateY(30px) scale(0.97);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.brand {
  text-align: center;
  margin-bottom: 30px;

  .brand-logo {
    width: 64px;
    height: 64px;
    margin: 0 auto 12px;
    border-radius: 20px;
    background: var(--meeture-gradient);
    border: 1px solid rgba(76, 111, 255, 0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    box-shadow:
      inset 0 1px 0 rgba(255,255,255,0.2),
      0 12px 30px -10px rgba(76, 111, 255,0.5),
      0 10px 24px -12px rgba(255, 122, 154,0.45);
    animation: meeture-glow 2.5s ease-in-out infinite;
  }
  @keyframes meeture-glow {
    0%,100% { filter: drop-shadow(0 4px 10px rgba(56, 189, 248,0.5)); transform: scale(1); }
    50%     { filter: drop-shadow(0 6px 16px rgba(255, 122, 154,0.6)); transform: scale(1.03); }
  }

  .brand-title {
    font-size: 28px;
    font-weight: 800;
    letter-spacing: 0.5px;
    margin: 0 0 6px;
    font-family: var(--meeture-font-display);
    /* 已经用 gradient-text (全局 Meeture 渐变)，再加一点 shadow 增强对比 */
    text-shadow: 0 4px 30px rgba(124, 110, 240,0.28);
  }

  .brand-sub {
    font-size: 14px;
    color: #8B94AA;
    margin: 0;
  }
}

.extra-line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: -4px 0 22px;
  font-size: 13px;

  .forget {
    color: #38BDF8;
    cursor: pointer;
    &:hover {
      color: #3BB6E0;
      text-decoration: underline;
    }
  }
}

.login-btn {
  width: 100%;
  height: 48px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 2px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 22px rgba(255, 107, 157, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;

  &:hover:not(.loading) {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(168, 85, 247, 0.5);
  }
  &:active:not(.loading) {
    transform: translateY(0);
  }
  &.loading {
    cursor: wait;
  }
}

.loader {
  width: 22px;
  height: 22px;
  border: 2.5px solid rgba(255, 255, 255, 0.4);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spinSlow 0.8s linear infinite;
}

.divider {
  position: relative;
  text-align: center;
  margin: 24px 0 18px;
  color: #c0c0cc;
  font-size: 13px;
  &::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    right: 0;
    height: 1px;
    background: #eee;
  }
  span {
    position: relative;
    background: rgba(238, 242, 252, 0.75);
    padding: 0 14px;
  }
}

.bottom-link {
  text-align: center;
  font-size: 14px;
  color: #8a8a9a;

  .link {
    color: #F26084;
    font-weight: 600;
    &:hover {
      text-decoration: underline;
    }
  }
}

.copyright {
  position: relative;
  z-index: 2;
  margin-top: 28px;
  font-size: 12px;
  color: #8B94AA;
}

.pwd-toggle {
  cursor: pointer;
  color: #aaa;
  &:hover {
    color: #F26084;
  }
}

:deep(.el-input__wrapper) {
  padding: 4px 14px;
  border-radius: 12px !important;
}
:deep(.el-form-item) {
  margin-bottom: 20px;
}

/* ================== LoginView 响应式 ================== */
@media (max-width: 1023px) {
  .login-page { min-height: 100dvh; }
  .bg-blob { opacity: 0.55; }
  .login-box {
    width: min(420px, 92vw);
    padding: 32px 28px;
  }
}
@media (max-width: 767px) {
  .login-box {
    width: 94vw;
    padding: 24px 20px;
    border-radius: 18px;
    margin-top: -20px;
  }
  .logo-wrap .logo-icon { font-size: 40px; }
  .app-title { font-size: 22px; }
  .app-slogan { font-size: 13px; }
  .section-title { font-size: 18px; margin: 16px 0 14px; }
  :deep(.el-form-item) { margin-bottom: 16px; }
  .btn-primary {
    height: 44px; font-size: 14.5px;
  }
  .footer-links {
    flex-direction: column; align-items: center; gap: 8px; margin-top: 12px;
  }
  .copyright { margin-top: 20px; font-size: 11.5px; }
}
@media (max-width: 479px) {
  .login-box {
    width: 100vw;
    height: calc(100dvh - 20px);
    margin: 10px 0 0;
    border-radius: 18px 18px 0 0;
    padding: 20px 18px 30px;
    box-shadow: 0 -8px 24px rgba(255, 107, 157, 0.18);
  }
  .logo-wrap { gap: 6px; }
  .logo-wrap .logo-icon { font-size: 34px; }
  .app-title { font-size: 19px; letter-spacing: 0.2px; }
  .app-slogan { font-size: 12px; }
  .section-title { font-size: 16px; margin: 14px 0 12px; }
}
</style>
