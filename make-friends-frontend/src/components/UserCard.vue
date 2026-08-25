<template>
  <div class="user-card" @click="goDetail">
    <!-- 顶部极光光晕 -->
    <div class="card-glow" :class="genderClass"></div>

    <!-- 头像（带光晕环） -->
    <div class="avatar-wrap">
      <div class="avatar-ring" :class="genderClass"></div>
      <el-avatar :size="82" :src="avatarUrl" class="avatar-img">
        <span class="avatar-init">{{ (user.nickname || '?').charAt(0) }}</span>
      </el-avatar>
      <div class="gender-badge" :class="genderClass">
        {{ genderEmoji(user.gender) }}
      </div>
    </div>

    <!-- 信息区 -->
    <div class="info">
      <div class="name-row">
        <span class="nickname">{{ user.nickname || '神秘用户' }}</span>
        <span class="age" :class="genderClass" v-if="user.age">{{ user.age }}岁</span>
      </div>
      <div class="meta-row">
        <span class="meta-item" v-if="user.city">
          <el-icon><Location /></el-icon>
          {{ user.city }}
        </span>
        <span class="meta-item" v-if="user.occupation">
          <el-icon><Briefcase /></el-icon>
          {{ user.occupation }}
        </span>
        <span class="meta-item" v-if="user.height">
          <el-icon><Histogram /></el-icon>
          {{ user.height }}cm
        </span>
      </div>
      <div class="hobby-tags" v-if="parsedHobbies.length">
        <span class="hobby-tag" v-for="h in parsedHobbies.slice(0, 3)" :key="h">{{ h }}</span>
        <span class="hobby-tag more" v-if="parsedHobbies.length > 3">+{{ parsedHobbies.length - 3 }}</span>
      </div>
      <p class="signature">{{ user.signature || '这个人很懒，还没有填写简介' }}</p>
    </div>

    <!-- 操作按钮区 -->
    <div class="actions">
      <div class="action-row">
        <button
          class="like-btn"
          :class="{ liked: liked }"
          @click.stop="onLike"
        >
          <span class="heart">{{ liked ? '♥' : '♡' }}</span>
          <span>{{ liked ? '已心动' : '心动' }}</span>
        </button>
        <button
          class="ai-match-btn"
          :disabled="aiLoading"
          @click.stop="onSoulMatch"
        >
          <span class="ai-icon">{{ aiLoading ? '⏳' : '✨' }}</span>
          <span>{{ aiLoading ? '匹配中' : '灵魂匹配' }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { Location, Briefcase, Histogram } from '@element-plus/icons-vue'
import { genderEmoji, resolveAvatar, parseHobbies } from '@/utils/format'
import { likeUser, unlikeUser } from '@/api/match'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { isLiked, addLiked, removeLiked } from '@/utils/likeCache'

const props = defineProps({ user: { type: Object, required: true } })
const emit = defineEmits(['liked', 'unliked', 'soulMatch'])
import { ref } from 'vue'
const router = useRouter()
const userStore = useUserStore()
const aiLoading = ref(false)
async function onSoulMatch() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  if (aiLoading.value) return
  aiLoading.value = true
  try {
    emit('soulMatch', props.user)
  } finally {
    setTimeout(() => { aiLoading.value = false }, 1200)
  }
}

const liked = computed(() => {
  const backendValue = props.user && (props.user.liked === true || props.user.isLiked === true || props.user.likedByMe === true)
  if (backendValue) return true
  return isLiked(props.user && props.user.id, userStore.userId)
})
const avatarUrl = computed(() => resolveAvatar(props.user.avatar, props.user.nickname))

const genderClass = computed(() => {
  const g = props.user.gender
  if (g === 1) return 'male'
  if (g === 2) return 'female'
  return 'secret'
})

const parsedHobbies = computed(() => parseHobbies(props.user.hobbies))

function goDetail() {
  router.push(`/user/${props.user.id}`)
}

async function onLike() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  try {
    if (liked.value) {
      await unlikeUser(props.user.id)
      removeLiked(props.user.id, userStore.userId)
      if (props.user) props.user.liked = false
      emit('unliked', props.user.id)
      ElMessage.success('已取消心动')
    } else {
      await likeUser(props.user.id)
      addLiked(props.user.id, userStore.userId)
      if (props.user) props.user.liked = true
      emit('liked', props.user.id)
      ElMessage.success('心动成功')
    }
  } catch (e) { /* handled */ }
}
</script>

<style lang="scss" scoped>
.user-card {
  --accent-cyan: #06B6D4;
  --accent-violet: #8B5CF6;
  --accent-pink: #EC4899;
  --accent-blue: #3B82F6;

  cursor: pointer;
  background: linear-gradient(165deg, rgba(22, 26, 52, 0.88) 0%, rgba(15, 23, 42, 0.92) 100%);
  border-radius: 20px;
  border: 1px solid rgba(139, 92, 246, 0.14);
  overflow: visible;
  position: relative;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  transition: transform 0.45s cubic-bezier(0.4, 0, 0.2, 1),
              box-shadow 0.45s ease,
              border-color 0.4s ease;
  display: flex;
  flex-direction: column;
  height: 380px;
  min-height: 380px;

  box-shadow:
    0 4px 24px rgba(0, 0, 0, 0.4),
    0 0 0 1px rgba(139, 92, 246, 0.04),
    inset 0 1px 0 rgba(255, 255, 255, 0.04);

  &::before {
    content: '';
    position: absolute;
    inset: -1px;
    border-radius: 21px;
    padding: 1px;
    background: conic-gradient(
      from 0deg,
      transparent 0%,
      rgba(139, 92, 246, 0.3) 20%,
      rgba(6, 182, 212, 0.2) 40%,
      transparent 60%,
      rgba(236, 72, 153, 0.25) 80%,
      transparent 100%
    );
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
            mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
            mask-composite: exclude;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.4s ease;
    z-index: 1;
  }

  &:hover {
    transform: translateY(-6px);
    border-color: transparent;
    box-shadow:
      0 20px 48px rgba(0, 0, 0, 0.55),
      0 0 0 1px rgba(139, 92, 246, 0.08),
      inset 0 1px 0 rgba(255, 255, 255, 0.06);

    &::before {
      opacity: 1;
      animation: rotate-border 4s linear infinite;
    }

    .card-glow { opacity: 1; }
    .avatar-ring { transform: translate(-50%, -50%) scale(1.08); opacity: 1; }
  }
}

@keyframes rotate-border {
  to { transform: rotate(360deg); }
}

.card-glow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 90px;
  border-radius: 20px 20px 0 0;
  opacity: 0.7;
  transition: opacity 0.4s ease;
  pointer-events: none;
  z-index: 0;

  &.male {
    background: linear-gradient(180deg,
      rgba(6, 182, 212, 0.28) 0%,
      rgba(59, 130, 246, 0.2) 40%,
      transparent 100%);
  }
  &.female {
    background: linear-gradient(180deg,
      rgba(139, 92, 246, 0.28) 0%,
      rgba(236, 72, 153, 0.2) 40%,
      transparent 100%);
  }
  &.secret {
    background: linear-gradient(180deg,
      rgba(71, 85, 105, 0.3) 0%,
      rgba(100, 116, 139, 0.2) 40%,
      transparent 100%);
  }
}

.avatar-wrap {
  position: relative;
  margin-top: 28px;
  display: flex;
  justify-content: center;
  z-index: 2;
}

.avatar-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100px;
  height: 100px;
  border-radius: 50%;
  opacity: 0.5;
  transition: transform 0.45s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.4s ease;
  pointer-events: none;

  &.male {
    background: radial-gradient(circle, rgba(6, 182, 212, 0.4) 0%, rgba(59, 130, 246, 0.2) 60%, transparent 70%);
  }
  &.female {
    background: radial-gradient(circle, rgba(139, 92, 246, 0.45) 0%, rgba(236, 72, 153, 0.2) 60%, transparent 70%);
  }
  &.secret {
    background: radial-gradient(circle, rgba(100, 116, 139, 0.4) 0%, rgba(71, 85, 105, 0.2) 60%, transparent 70%);
  }
}

.avatar-img {
  border: 3px solid rgba(255, 255, 255, 0.15);
  background: rgba(22, 26, 52, 0.9);
  box-shadow:
    0 8px 24px rgba(0, 0, 0, 0.45),
    0 0 0 1px rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  transition: transform 0.45s cubic-bezier(0.4, 0, 0.2, 1),
              box-shadow 0.4s ease;
}

.user-card:hover .avatar-img {
  box-shadow:
    0 12px 32px rgba(0, 0, 0, 0.5),
    0 0 0 1px rgba(255, 255, 255, 0.1),
    0 0 24px rgba(139, 92, 246, 0.2);
}

.avatar-init {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  font-size: 32px;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, #5B8DEF, #89A9F3);
  border-radius: 50%;
}

.gender-badge {
  position: absolute;
  bottom: 4px;
  right: 50%;
  transform: translateX(42px);
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  color: #fff;
  border: 2px solid rgba(15, 23, 42, 0.95);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);

  &.male { background: linear-gradient(135deg, #06B6D4, #3B82F6); }
  &.female { background: linear-gradient(135deg, #8B5CF6, #EC4899); }
  &.secret { background: linear-gradient(135deg, #64748B, #94A3B8); }
}

.info {
  padding: 12px 18px 6px;
  text-align: center;
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 0;
  position: relative;
  z-index: 2;
}

.name-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-bottom: 6px;

  .nickname {
    font-size: 17px;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.96);
    letter-spacing: 0.01em;
  }

  .age {
    font-size: 12px;
    padding: 3px 12px;
    border-radius: 999px;
    color: #fff;
    font-weight: 600;
    letter-spacing: 0.02em;

    &.male { background: linear-gradient(135deg, rgba(6, 182, 212, 0.85), rgba(59, 130, 246, 0.85)); }
    &.female { background: linear-gradient(135deg, rgba(139, 92, 246, 0.85), rgba(236, 72, 153, 0.85)); }
    &.secret { background: linear-gradient(135deg, rgba(100, 116, 139, 0.85), rgba(148, 163, 184, 0.85)); }
  }
}

.meta-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-bottom: 6px;
  flex-wrap: wrap;

  .meta-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    color: rgba(255, 255, 255, 0.55);

    .el-icon { font-size: 13px; color: rgba(139, 92, 246, 0.7); }
  }
}

.hobby-tags {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 6px;

  .hobby-tag {
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(6, 182, 212, 0.15));
    color: rgba(196, 181, 253, 0.9);
    font-weight: 500;
    white-space: nowrap;
    border: 1px solid rgba(139, 92, 246, 0.15);

    &.more {
      background: rgba(255, 255, 255, 0.08);
      color: rgba(255, 255, 255, 0.55);
      border-color: rgba(255, 255, 255, 0.08);
    }
  }
}

.signature {
  margin: auto 0 0;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.45);
  line-height: 1.5;
  height: 38px;
  min-height: 38px;
  max-height: 38px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  padding: 0 4px;
}

.actions {
  padding: 0 14px 14px;
  margin-top: auto;
  position: relative;
  z-index: 2;
}

.action-row {
  display: flex;
  gap: 8px;
}

.like-btn {
  flex: 1;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 0;
  border: 1px solid rgba(139, 92, 246, 0.2);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
  color: rgba(196, 181, 253, 0.9);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

  .heart { font-size: 15px; line-height: 1; transition: transform 0.25s ease; }

  &:hover {
    border-color: rgba(139, 92, 246, 0.4);
    background: rgba(139, 92, 246, 0.12);
    color: #fff;
    box-shadow: 0 4px 16px rgba(139, 92, 246, 0.2);

    .heart { transform: scale(1.15); }
  }

  &.liked {
    background: linear-gradient(135deg, rgba(236, 72, 153, 0.9), rgba(139, 92, 246, 0.9));
    border-color: transparent;
    color: #fff;
    box-shadow: 0 4px 20px rgba(236, 72, 153, 0.35);

    .heart { animation: heartBeat 0.6s ease; }
  }
}

.ai-match-btn {
  flex: 1;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 0;
  border: 1px solid rgba(6, 182, 212, 0.22);
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(6, 182, 212, 0.12), rgba(139, 92, 246, 0.12));
  color: rgba(167, 243, 208, 0.9);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

  .ai-icon { font-size: 14px; line-height: 1; }

  &:hover:not(:disabled) {
    border-color: transparent;
    background: linear-gradient(135deg, rgba(6, 182, 212, 0.85), rgba(139, 92, 246, 0.85));
    color: #fff;
    box-shadow: 0 6px 22px rgba(6, 182, 212, 0.3);
    transform: translateY(-1px);
  }

  &:disabled {
    opacity: 0.55;
    cursor: not-allowed;
  }
}

@keyframes heartBeat {
  0% { transform: scale(1); }
  30% { transform: scale(1.3); }
  60% { transform: scale(0.95); }
  100% { transform: scale(1); }
}
</style>