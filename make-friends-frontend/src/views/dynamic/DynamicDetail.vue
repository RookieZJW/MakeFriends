<template>
  <div class="detail-page" v-loading="loading">
    <div class="detail-shell">
      <!-- 左侧：沉浸式图片舞台 -->
      <aside class="media-stage" v-if="dynamic.id">
        <div class="stage-ambient" :style="ambientStyle"></div>
        <div class="stage-overlay"></div>

        <div class="stage-topbar">
          <button class="stage-back" @click="goBack">
            <el-icon><ArrowLeft /></el-icon><span>返回广场</span>
          </button>
          <span class="stage-count" v-if="imageList.length > 1">
            {{ activeImageIndex + 1 }} / {{ imageList.length }}
          </span>
        </div>

        <div class="stage-body">
          <template v-if="imageList.length">
            <img
              class="stage-image"
              :src="resolveImage(imageList[activeImageIndex])"
              alt=""
              @click="previewIndex = activeImageIndex"
            />
            <div class="stage-nav" v-if="imageList.length > 1">
              <button class="nav-arrow" @click="prevImage" aria-label="上一张">‹</button>
              <button class="nav-arrow" @click="nextImage" aria-label="下一张">›</button>
            </div>
          </template>
          <div class="stage-noimage" v-else>
            <div class="sparkles"><i></i><i></i><i></i><i></i><i></i></div>
            <div class="noimage-mark">✦</div>
            <p>这条动态很纯粹，只有文字的故事</p>
          </div>
        </div>

        <div class="stage-thumbs" v-if="imageList.length > 1">
          <div
            v-for="(img, i) in imageList"
            :key="i"
            class="thumb"
            :class="{ active: i === activeImageIndex }"
            @click="activeImageIndex = i"
          >
            <img :src="resolveImage(img)" alt="" />
          </div>
        </div>
      </aside>

      <!-- 右侧：内容 + 评论面板 -->
      <section class="info-panel" v-if="dynamic.id">
        <div class="panel-author">
          <el-avatar :size="46" :src="resolveAvatar(dynamic.avatar, dynamic.nickname)" class="clickable" @click="goUser" />
          <div class="author-meta">
            <span class="author-name" @click="goUser">{{ dynamic.nickname || '匿名用户' }}</span>
            <span class="author-time">{{ formatRelativeTime(dynamic.createdAt) }} · {{ formatDateTime(dynamic.createdAt) }}</span>
          </div>
        </div>

        <div class="panel-content">{{ dynamic.content }}</div>

        <div class="panel-actions">
          <button class="action-btn" :class="{ active: liked }" @click="onLike">
            <span class="icon" :class="{ 'heart-beat': liked }">{{ liked ? '♥' : '♡' }}</span>
            <span>{{ likeCount }}</span>
          </button>
          <button class="action-btn">
            <el-icon><ChatDotRound /></el-icon>
            <span>{{ totalCommentCount }}</span>
          </button>
          <button class="action-btn" @click="onShare">
            <el-icon><Share /></el-icon><span>分享</span>
          </button>
        </div>

        <div class="panel-comments">
          <h3 class="section-title"><span class="bar"></span>评论 ({{ totalCommentCount }})</h3>

          <div class="comment-input">
            <el-avatar :size="38" :src="resolveAvatar(userStore.userInfo && userStore.userInfo.avatar, userStore.nickname)" />
            <el-input
              v-model="commentText"
              placeholder="说点什么吧..."
              @keyup.enter="onComment"
            />
            <button class="mf-btn" @click="onComment" :disabled="!commentText.trim()">发送</button>
          </div>

          <div class="comment-list" v-if="commentTree.length">
            <CommentItem
              v-for="c in commentTree"
              :key="c.id"
              :data="c"
              @reply="onReply"
            />
          </div>
          <div v-else class="empty-comment">
            还没有评论，快来抢沙发吧~
          </div>
        </div>
      </section>
    </div>

    <el-image-viewer v-if="previewIndex >= 0" :url-list="previewList" :initial-index="previewIndex" @close="previewIndex = -1" />

    <!-- 回复输入弹框 -->
    <el-dialog v-model="replyVisible" width="460px" class="reply-dialog">
      <template #header>
        <div class="reply-dialog-title">
          <span>回复</span>
          <span class="reply-target-hint" v-if="replyTarget">
            回复 <b>{{ replyTarget.nickname || '匿名用户' }}</b> 的评论
          </span>
        </div>
      </template>
      <el-input v-model="replyText" placeholder="写下你的回复..." type="textarea" :rows="3" />
      <template #footer>
        <button class="mf-btn is-ghost" @click="replyVisible = false">取消</button>
        <button class="mf-btn" @click="submitReply" :disabled="!replyText.trim()">回复</button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ChatDotRound, Share, ArrowLeft } from '@element-plus/icons-vue'
import CommentItem from '@/components/CommentItem.vue'
import { getDynamicDetail, toggleLike, getComments, addComment } from '@/api/dynamic'
import { formatRelativeTime, formatDateTime, resolveAvatar, resolveImage } from '@/utils/format'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const dynamic = ref({})
const liked = ref(false)
const likeCount = ref(0)
const commentList = ref([])
const commentText = ref('')
const activeImageIndex = ref(0)

const replyVisible = ref(false)
const replyText = ref('')
const replyTarget = ref(null)

const previewIndex = ref(-1)

const imageList = computed(() => {
  const imgs = dynamic.value.images || dynamic.value.imageList
  if (!imgs) return []
  if (Array.isArray(imgs)) return imgs
  return String(imgs).split(',').filter(Boolean)
})

const previewList = computed(() => imageList.value.map((i) => resolveImage(i)))

// 舞台氛围背景：用当前图片做模糊放大，营造沉浸感
const ambientStyle = computed(() => {
  if (!imageList.value.length) return {}
  return { backgroundImage: `url("${resolveImage(imageList.value[activeImageIndex.value])}")` }
})

function prevImage() {
  const n = imageList.value.length
  if (n > 1) activeImageIndex.value = (activeImageIndex.value - 1 + n) % n
}
function nextImage() {
  const n = imageList.value.length
  if (n > 1) activeImageIndex.value = (activeImageIndex.value + 1) % n
}
function goBack() {
  router.back()
}

function buildCommentTree(flatList) {
  if (!flatList || !flatList.length) return []
  const map = {}
  flatList.forEach(item => { map[item.id] = { ...item, children: [] } })

  function findRootId(id) {
    let cur = id
    while (true) {
      const node = map[cur]
      if (!node || !node.parentId || !map[node.parentId]) return cur
      cur = node.parentId
    }
  }

  const roots = []
  flatList.forEach(item => {
    const node = map[item.id]
    const isRoot = !item.parentId || !map[item.parentId]
    if (isRoot) {
      roots.push(node)
    } else {
      const rootId = findRootId(item.id)
      if (rootId !== item.id && map[rootId]) {
        map[rootId].children.push(node)
      } else {
        roots.push(node)
      }
    }
  })
  return roots
}

const commentTree = computed(() => buildCommentTree(commentList.value))

const totalCommentCount = computed(() => commentList.value.length)

async function loadDetail() {
  loading.value = true
  try {
    const res = await getDynamicDetail(route.params.id)
    dynamic.value = res.data || res
    liked.value = !!dynamic.value.liked
    likeCount.value = dynamic.value.likeCount || 0
    activeImageIndex.value = 0
    try {
      const cRes = await getComments(route.params.id)
      commentList.value = Array.isArray(cRes.data) ? cRes.data : (cRes.data && cRes.data.records ? cRes.data.records : [])
    } catch (e) {
      commentList.value = []
    }
  } catch (e) {
    ElMessage.error('动态不存在或已被删除')
  } finally {
    loading.value = false
  }
}

function goUser() {
  if (dynamic.value.userId) router.push(`/user/${dynamic.value.userId}`)
}

async function onLike() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  try {
    await toggleLike(dynamic.value.id)
    liked.value = !liked.value
    likeCount.value += liked.value ? 1 : -1
  } catch (e) {
  }
}

async function onComment() {
  const text = commentText.value.trim()
  if (!text) return
  try {
    await addComment({ dynamicId: dynamic.value.id, content: text })
    ElMessage.success('评论成功')
    commentText.value = ''
    const cRes = await getComments(route.params.id)
    commentList.value = Array.isArray(cRes.data) ? cRes.data : (cRes.data && cRes.data.records ? cRes.data.records : [])
  } catch (e) {
  }
}

function onReply(comment) {
  replyTarget.value = comment
  replyText.value = ''
  replyVisible.value = true
}

async function submitReply() {
  const text = replyText.value.trim()
  if (!text || !replyTarget.value) return
  try {
    await addComment({
      dynamicId: dynamic.value.id,
      parentId: replyTarget.value.id,
      content: text
    })
    ElMessage.success('回复成功')
    replyVisible.value = false
    const cRes = await getComments(route.params.id)
    commentList.value = Array.isArray(cRes.data) ? cRes.data : (cRes.data && cRes.data.records ? cRes.data.records : [])
  } catch (e) {
  }
}

function onShare() {
  ElMessage.success('链接已复制（演示）')
}

onMounted(() => {
  loadDetail()
})
</script>

<style lang="scss" scoped>
.detail-page {
  padding: 24px 0 60px;
  min-height: 70vh;
}

/* 沉浸式双栏：左侧图片舞台 + 右侧内容面板 */
.detail-shell {
  max-width: 1240px;
  margin: 0 auto;
  padding: 0 32px;
  display: flex;
  align-items: flex-start;
  gap: 24px;
}

/* ============ 左侧：图片舞台 ============ */
.media-stage {
  position: sticky;
  top: 76px;
  flex: 1 1 0;
  min-width: 0;
  height: calc(100vh - 120px);
  min-height: 480px;
  border-radius: 24px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #1b1d3a 0%, #2a1f4e 50%, #3a2158 100%);
  box-shadow: 0 24px 60px -24px rgba(40, 25, 80, 0.55);
}

.stage-ambient {
  position: absolute;
  inset: -40px;
  background-size: cover;
  background-position: center;
  filter: blur(70px) saturate(1.4);
  opacity: 0.55;
  transform: scale(1.15);
  transition: background-image 0.4s ease;
}

.stage-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(18, 16, 40, 0.45) 0%, rgba(18, 16, 40, 0.05) 35%, rgba(18, 16, 40, 0.05) 65%, rgba(18, 16, 40, 0.6) 100%);
}

.stage-topbar {
  position: relative;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 20px;
}

.stage-back {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(10px);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.25s ease;
  .el-icon { font-size: 15px; }
  &:hover { background: rgba(255, 255, 255, 0.24); }
}

.stage-count {
  padding: 6px 14px;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(10px);
  color: rgba(255, 255, 255, 0.9);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 1px;
}

.stage-body {
  position: relative;
  z-index: 2;
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px 36px 18px;
}

.stage-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 14px;
  box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
  cursor: zoom-in;
  animation: stageIn 0.45s ease;
}

@keyframes stageIn {
  from { opacity: 0; transform: scale(0.97); }
  to { opacity: 1; transform: scale(1); }
}

.stage-nav {
  position: absolute;
  top: 50%;
  left: 0;
  right: 0;
  transform: translateY(-50%);
  display: flex;
  justify-content: space-between;
  padding: 0 8px;
  pointer-events: none;
}

.nav-arrow {
  pointer-events: auto;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(10px);
  color: #fff;
  font-size: 26px;
  line-height: 1;
  cursor: pointer;
  transition: all 0.25s ease;
  &:hover { background: rgba(255, 255, 255, 0.28); transform: scale(1.08); }
}

.stage-noimage {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: rgba(255, 255, 255, 0.85);
  .noimage-mark {
    font-size: 72px;
    line-height: 1;
    background: linear-gradient(135deg, #FFB3D0, #B7A6FF);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 6px 20px rgba(180, 140, 255, 0.5));
  }
  p { margin: 0; font-size: 15px; letter-spacing: 1px; }
}

.sparkles {
  position: absolute;
  inset: 0;
  i {
    position: absolute;
    width: 5px; height: 5px;
    border-radius: 50%;
    background: #fff;
    opacity: 0.6;
    animation: twinkle 3s ease-in-out infinite;
    &:nth-child(1) { top: 24%; left: 32%; animation-delay: 0s; }
    &:nth-child(2) { top: 36%; right: 30%; animation-delay: 0.6s; }
    &:nth-child(3) { bottom: 32%; left: 38%; animation-delay: 1.2s; }
    &:nth-child(4) { bottom: 26%; right: 34%; animation-delay: 1.8s; }
    &:nth-child(5) { top: 50%; right: 42%; animation-delay: 2.4s; }
  }
}
@keyframes twinkle {
  0%, 100% { opacity: 0.15; transform: scale(0.8); }
  50% { opacity: 0.85; transform: scale(1.4); }
}

.stage-thumbs {
  position: relative;
  z-index: 3;
  display: flex;
  gap: 10px;
  padding: 14px 20px 20px;
  overflow-x: auto;
  justify-content: center;
  .thumb {
    width: 62px;
    height: 50px;
    flex-shrink: 0;
    border-radius: 8px;
    overflow: hidden;
    border: 2px solid rgba(255, 255, 255, 0.3);
    cursor: pointer;
    opacity: 0.6;
    transition: all 0.25s ease;
    img { width: 100%; height: 100%; object-fit: cover; }
    &:hover { opacity: 0.9; }
    &.active {
      opacity: 1;
      border-color: #FF7A9A;
      box-shadow: 0 0 0 2px rgba(255, 122, 154, 0.4);
      transform: translateY(-2px);
    }
  }
}

/* ============ 右侧：内容面板 ============ */
.info-panel {
  width: 420px;
  flex-shrink: 0;
  padding: 26px 26px 8px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(18px);
  border: 1px solid #EDF0F8;
  box-shadow: 0 18px 48px -22px rgba(76, 111, 255, 0.28);
}

.panel-author {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 18px;
  border-bottom: 1px solid #F0F2F8;
  .clickable {
    cursor: pointer;
    border: 2px solid #fff;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  }
  .author-meta {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 4px;
    .author-name {
      font-size: 16px;
      font-weight: 700;
      color: #1F2A44;
      cursor: pointer;
      &:hover { color: #F26084; }
    }
    .author-time { font-size: 12px; color: #8B94AA; }
  }
}

.panel-content {
  font-size: 15.5px;
  line-height: 1.85;
  color: #1F2A44;
  white-space: pre-wrap;
  word-break: break-word;
  padding: 20px 0;
}

.panel-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 14px 0;
  border-top: 1px solid #F0F2F8;
  border-bottom: 1px solid #F0F2F8;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 18px;
  border: none;
  background: transparent;
  border-radius: 999px;
  cursor: pointer;
  font-size: 14px;
  color: #7A7A8A;
  transition: all 0.25s ease;
  .icon { font-size: 18px; line-height: 1; }
  &:hover {
    background: linear-gradient(135deg, #FFF0F5 0%, #F3E8FF 100%);
    color: #F26084;
  }
  &.active {
    color: #F26084;
    background: #FFF0F5;
    .icon { color: #F26084; }
  }
}

.panel-comments {
  padding-top: 20px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 17px;
  font-weight: 700;
  color: #1F2A44;
  margin: 0 0 18px;
  .bar {
    width: 5px;
    height: 18px;
    border-radius: 3px;
    background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
  }
}

.comment-input {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
  .mf-btn {
    padding: 9px 18px;
    flex-shrink: 0;
  }
}

.comment-list {
  border-top: 1px solid #F0F2F8;
  padding-top: 4px;
}

.empty-comment {
  text-align: center;
  padding: 30px 0;
  color: #8B94AA;
  font-size: 14px;
}

.reply-dialog {
  :deep(.el-dialog__header) {
    padding: 18px 24px 10px;
    border-bottom: 1px solid #f3f3f7;
  }
  :deep(.el-dialog__body) {
    padding: 16px 24px 10px;
  }
}

.reply-dialog-title {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 16px;
  font-weight: 700;
  color: #1F2A44;
  .reply-target-hint {
    font-size: 13px;
    font-weight: 500;
    color: #6b6b7b;
    b { color: #7C6EF0; }
  }
}

/* ================== 响应式 ================== */
@media (max-width: 1023px) {
  .detail-page { padding: 18px 0 40px; }
  .detail-shell { max-width: 900px; padding: 0 24px; }
  .info-panel { width: 380px; }
}

@media (max-width: 767px) {
  .detail-page { padding: 12px 0 24px; }
  .detail-shell { flex-direction: column; padding: 0 14px; gap: 14px; }
  .media-stage {
    position: relative;
    top: 0;
    width: 100%;
    height: 46vh;
    min-height: 300px;
    border-radius: 16px;
  }
  .stage-body { padding: 6px 18px 14px; }
  .info-panel {
    width: 100%;
    padding: 18px 16px 8px;
    border-radius: 16px;
  }
  .panel-content { font-size: 15px; padding: 16px 0; }
  .comment-input { flex-direction: column; align-items: stretch; gap: 8px; }
  .comment-input .mf-btn { width: 100%; justify-content: center; }
  .section-title { font-size: 16px; }
}

@media (max-width: 479px) {
  .media-stage { height: 40vh; min-height: 260px; }
  .info-panel { padding: 16px 12px 8px; }
  .stage-thumbs .thumb { width: 52px; height: 42px; }
}
</style>
