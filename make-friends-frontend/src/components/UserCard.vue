<template>
  <article class="profile-card" @click="goDetail">
    <div class="card-cover" :class="genderClass">
      <span class="cover-dot"></span>
      <span class="cover-label">{{ genderText }}</span>
    </div>

    <div class="avatar-wrap">
      <el-avatar :size="70" :src="avatarUrl" class="avatar">
        <span>{{ firstChar }}</span>
      </el-avatar>
      <i class="avatar-status"></i>
    </div>

    <div class="card-body">
      <div class="name-line">
        <strong>{{ user.nickname || '神秘同学' }}</strong>
        <span v-if="user.age" class="age-chip">{{ user.age }}岁</span>
      </div>
      <div class="meta-line">
        <span v-if="user.city">📍 {{ user.city }}</span>
        <span v-if="user.occupation">🎓 {{ user.occupation }}</span>
      </div>
      <p class="signature">{{ user.signature || '这个人还没写简介，去打个招呼吧～' }}</p>
      <div class="tag-line" v-if="parsedHobbies.length">
        <span v-for="h in parsedHobbies.slice(0, 3)" :key="h">{{ h }}</span>
        <span v-if="parsedHobbies.length > 3" class="more">+{{ parsedHobbies.length - 3 }}</span>
      </div>
    </div>

    <div class="card-foot">
      <button class="like-btn" :class="{ liked }" @click.stop="onLike">
        <span>{{ liked ? '♥' : '♡' }}</span> {{ liked ? '已心动' : '心动' }}
      </button>
      <button class="match-btn" :disabled="aiLoading" @click.stop="onSoulMatch">
        <span>✦</span> {{ aiLoading ? '匹配中' : '测默契' }}
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { resolveAvatar, parseHobbies } from '@/utils/format'
import { likeUser, unlikeUser } from '@/api/match'
import { useUserStore } from '@/stores/user'
import { isLiked, addLiked, removeLiked } from '@/utils/likeCache'

const props = defineProps({ user: { type: Object, required: true } })
const emit = defineEmits(['liked', 'unliked', 'soulMatch'])

const router = useRouter()
const userStore = useUserStore()
const aiLoading = ref(false)

const liked = computed(() => {
  const backendValue = props.user && (props.user.liked === true || props.user.isLiked === true || props.user.likedByMe === true)
  return backendValue ? true : isLiked(props.user && props.user.id, userStore.userId)
})
const avatarUrl = computed(() => resolveAvatar(props.user.avatar, props.user.nickname))
const firstChar = computed(() => (props.user.nickname || '?').trim().charAt(0).toUpperCase())
const genderClass = computed(() => {
  const g = props.user.gender
  if (g === 1) return 'male'
  if (g === 2) return 'female'
  return 'secret'
})
const genderText = computed(() => {
  const map = { male: '男生', female: '女生', secret: '同学' }
  return map[genderClass.value]
})
const parsedHobbies = computed(() => parseHobbies(props.user.hobbies))

function goDetail() { router.push(`/user/${props.user.id}`) }

async function onSoulMatch() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  if (aiLoading.value) return
  aiLoading.value = true
  try { emit('soulMatch', props.user) }
  finally { setTimeout(() => { aiLoading.value = false }, 1200) }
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
  } catch (e) { /* 拦截器已处理 */ }
}
</script>

<style lang="scss" scoped>
.profile-card {
  --ink: #1f2a44;
  --muted: #7b849b;
  --blue: #4c6fff;
  --pink: #ff7a9a;
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  height: 318px;
  background: #fff;
  border: 1px solid #e9edf6;
  border-radius: 18px;
  overflow: hidden;
  cursor: pointer;
  box-shadow: 0 12px 30px -22px rgba(43, 62, 120, .45);
  transition: transform .3s cubic-bezier(.2,.8,.2,1), box-shadow .3s ease, border-color .3s ease;

  &:hover {
    transform: translateY(-5px);
    border-color: #d7e0ff;
    box-shadow: 0 22px 44px -24px rgba(43, 62, 120, .5);
    .card-cover { transform: scale(1.04); }
    .avatar { transform: scale(1.04); }
  }
}

.card-cover {
  height: 84px;
  flex: 0 0 84px;
  position: relative;
  overflow: hidden;
  transition: transform .4s ease;
  &.male { background: linear-gradient(120deg, #dcecff 0%, #c9dcff 55%, #e8f1ff 100%); }
  &.female { background: linear-gradient(120deg, #ffe6ee 0%, #ffd9e6 55%, #fff0f5 100%); }
  &.secret { background: linear-gradient(120deg, #e8ebf4 0%, #dce2ef 55%, #f0f2f7 100%); }
  &::after {
    content: '';
    position: absolute;
    width: 150px; height: 150px;
    right: -40px; top: -80px;
    border-radius: 50%;
    background: rgba(255,255,255,.45);
  }
}
.cover-dot {
  position: absolute; left: 16px; top: 15px;
  width: 7px; height: 7px; border-radius: 50%;
  background: #fff; box-shadow: 0 0 0 5px rgba(255,255,255,.32);
}
.cover-label {
  position: absolute; right: 14px; top: 13px;
  font-size: 11px; font-weight: 700; color: #fff;
  background: rgba(255,255,255,.35); padding: 4px 10px; border-radius: 999px;
  backdrop-filter: blur(6px);
}

.avatar-wrap { position: relative; margin: -34px 0 0 18px; z-index: 2; width: fit-content; }
.avatar {
  border: 3px solid #fff;
  box-shadow: 0 8px 18px -8px rgba(43,62,120,.4);
  transition: transform .3s ease;
  :deep(.el-avatar) { background: linear-gradient(135deg, #dbe6ff, #ffdfe9); }
  span { font-size: 26px; font-weight: 800; color: #6074a6; }
}
.avatar-status {
  position: absolute; right: 2px; bottom: 4px;
  width: 11px; height: 11px; border-radius: 50%;
  background: #35b37e; border: 2px solid #fff;
}

.card-body { padding: 12px 18px 8px; flex: 1; min-height: 0; }
.name-line { display: flex; align-items: center; gap: 8px; }
.name-line strong { font-size: 16px; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.age-chip { font-size: 11px; font-weight: 700; color: var(--blue); background: #eef3ff; padding: 3px 8px; border-radius: 999px; flex: 0 0 auto; }
.meta-line { display: flex; flex-wrap: wrap; gap: 8px 12px; margin-top: 7px; font-size: 11px; color: var(--muted); }
.signature {
  margin: 10px 0 8px;
  font-size: 12px; line-height: 1.55; color: #6b7386;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  min-height: 37px;
}
.tag-line { display: flex; flex-wrap: wrap; gap: 6px; }
.tag-line span { font-size: 10px; color: #6b7ea8; background: #f3f6ff; border: 1px solid #e9eefb; border-radius: 999px; padding: 3px 9px; }
.tag-line span.more { color: #a2aabd; background: #f8f9fc; }

.card-foot {
  display: flex; gap: 8px; padding: 10px 14px 14px;
  border-top: 1px solid #f1f3f9;
  button {
    flex: 1; height: 34px; border-radius: 10px; cursor: pointer;
    font-size: 12px; font-weight: 700; display: inline-flex; align-items: center; justify-content: center; gap: 4px;
    transition: transform .2s ease, background .2s ease, border-color .2s ease;
    &:hover { transform: translateY(-1px); }
  }
}
.like-btn { border: 1px solid #e8ecf5; background: #fff; color: #7b849b; }
.like-btn:hover { border-color: var(--pink); color: var(--pink); }
.like-btn.liked { background: #fff0f4; border-color: #ffd3e0; color: var(--pink); }
.match-btn { border: 0; background: var(--blue); color: #fff; }
.match-btn:hover { background: #3d5ef0; }
.match-btn:disabled { opacity: .6; cursor: not-allowed; transform: none; }
</style>
