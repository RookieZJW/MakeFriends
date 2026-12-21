<template>
  <div class="home-page">
    <!-- 轻量校园风背景：米白底 + 柔和光斑 + 细网格 -->
    <div class="page-bg" aria-hidden="true">
      <span class="blob blob-a"></span>
      <span class="blob blob-b"></span>
      <span class="blob blob-c"></span>
    </div>

    <!-- ========== Hero ========== -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-copy">
          <span class="eyebrow"><i></i> MEETURE · 校园同频计划</span>
          <h1>在校园里，<br />遇见<span class="hl">聊得来</span>的人</h1>
          <p class="hero-desc">{{ greeting }}，{{ userStore.nickname || '同学' }}。课间、食堂、图书馆，把生活里的小确幸分享给同频的人。</p>
          <div class="hero-actions">
            <button class="btn-primary" @click="scrollToPeople">
              看看今天的人 <span aria-hidden="true">→</span>
            </button>
            <router-link to="/ai-chat" class="btn-ghost">和 AI 伙伴聊聊</router-link>
          </div>
          <div class="hero-notes">
            <span><b>✓</b> 校园真人认证</span>
            <span><b>✓</b> 兴趣同频推荐</span>
            <span><b>✓</b> 资料真实可查</span>
          </div>
        </div>

        <div class="hero-showcase">
          <div class="showcase-top">
            <div>
              <span class="showcase-kicker">TODAY'S PICKS</span>
              <h3>今日同频</h3>
            </div>
            <span class="live-pill"><i></i> 实时更新</span>
          </div>
          <div class="mini-list">
            <div v-for="(u, i) in topUsers" :key="u.id || i" class="mini-item" :class="'mini-' + i">
              <div class="mini-avatar">
                <img v-if="avatarOf(u)" :src="avatarOf(u)" :alt="u.nickname" />
                <span v-else>{{ firstChar(u) }}</span>
              </div>
              <div class="mini-info">
                <strong>{{ u.nickname || '同学' }}</strong>
                <small>{{ u.occupation || '同校同学' }} · {{ u.city || '同城' }}</small>
              </div>
              <span class="mini-score">{{ 96 - i * 4 }}%</span>
            </div>
          </div>
          <div class="showcase-foot">
            <span class="face-row">
              <i v-for="(u, i) in topUsers" :key="'f' + i">{{ firstChar(u) }}</i>
            </span>
            已有 <b>{{ totalUsers || userList.length }}</b> 位同学加入了今天的相遇
          </div>
        </div>
      </div>
    </section>

    <!-- ========== 筛选 ========== -->
    <section class="container filter-section">
      <div class="section-head">
        <div>
          <span class="kicker">筛选条件</span>
          <h2>想认识什么样的人？</h2>
        </div>
        <span class="section-hint">选一个条件，马上看看谁在线</span>
      </div>
      <div class="filter-card">
        <div class="filter-grid">
          <label class="field">
            <span>性别</span>
            <el-select v-model="filter.gender" placeholder="不限" clearable size="large">
              <el-option label="小哥哥" :value="1" />
              <el-option label="小仙女" :value="2" />
            </el-select>
          </label>
          <label class="field">
            <span>城市</span>
            <el-input v-model="filter.city" placeholder="例如：郑州" clearable size="large" :prefix-icon="Location" />
          </label>
          <label class="field">
            <span>年龄</span>
            <el-select v-model="filter.ageRange" placeholder="不限" clearable size="large">
              <el-option label="18-25岁" value="18-25" />
              <el-option label="26-30岁" value="26-30" />
              <el-option label="31-35岁" value="31-35" />
              <el-option label="35岁以上" value="35-99" />
            </el-select>
          </label>
          <label class="field">
            <span>职业</span>
            <el-select v-model="filter.occupation" placeholder="不限" clearable size="large" filterable>
              <el-option v-for="o in occupationOptions" :key="o.name" :label="o.name" :value="o.name" />
            </el-select>
          </label>
          <label class="field">
            <span>爱好</span>
            <el-select v-model="filter.hobby" placeholder="不限" clearable size="large" filterable>
              <el-option v-for="h in hobbyOptions" :key="h.name" :label="h.name" :value="h.name" />
            </el-select>
          </label>
          <div class="filter-btns">
            <button class="btn-search" @click="loadUsers(true)">
              <el-icon><Search /></el-icon> 开始匹配
            </button>
            <button class="btn-reset" @click="resetFilter">重置</button>
          </div>
        </div>
        <div class="quick-row">
          <span>快速找：</span>
          <button v-for="q in quickFilters" :key="q.label" @click="applyQuick(q)">{{ q.label }}</button>
        </div>
      </div>
    </section>

    <!-- ========== 用户推荐 ========== -->
    <section class="container people-section" ref="peopleSection">
      <div class="section-head people-head">
        <div>
          <span class="kicker">为你推荐</span>
          <h2>今天想认识谁</h2>
          <p>根据兴趣、城市和性格挑的，先打个招呼吧</p>
        </div>
        <span class="count-pill">{{ userList.length }} 位同频者</span>
      </div>

      <div v-loading="loading" class="user-grid">
        <UserCard
          v-for="u in userList"
          :key="u.id"
          :user="u"
          @liked="onUserLiked"
          @unliked="onUserUnliked"
          @soulMatch="onSoulMatch"
        />
        <div v-if="!loading && userList.length === 0" class="empty-box">
          <div class="empty-icon">🔎</div>
          <strong>这里暂时还没人</strong>
          <span>换个条件试试，也许下一秒就遇到了</span>
          <button @click="resetFilter">清空筛选</button>
        </div>
      </div>

      <div class="load-more" v-if="hasMore && !loading">
        <button @click="loadUsers()">继续看看 <span>↓</span></button>
      </div>
    </section>

    <!-- ========== 默契匹配结果 ========== -->
    <Teleport to="body">
      <el-dialog v-model="smDialogVisible" width="min(660px, 94vw)" class="match-dialog" destroy-on-close>
        <template #header>
          <div class="match-head">
            <div>
              <strong>默契分析</strong>
              <span v-if="smTargetUser">你和 {{ smTargetUser.nickname || 'TA' }} 的契合度</span>
            </div>
            <button class="match-close" @click="smDialogVisible = false">×</button>
          </div>
        </template>
        <div v-loading="smLoading" class="match-body">
          <template v-if="smLoading && !smResult">
            <div class="match-loading"><i></i><span>正在分析你们的兴趣与性格…</span></div>
          </template>
          <template v-else-if="smResult">
            <div class="match-score-row">
              <div class="score-badge">
                <b>{{ smAnimatedScore }}</b><span>分</span>
                <small>契合度</small>
              </div>
              <div class="match-level">
                <strong>{{ levelMeta(smResult.level).emoji }} {{ levelMeta(smResult.level).label }}</strong>
                <p>{{ smResult.summary }}</p>
                <button @click="onRefreshSoulMatch">重新生成</button>
              </div>
            </div>
            <div class="match-block" v-if="smResult.dimensions && smResult.dimensions.length">
              <h4>各维度表现</h4>
              <div v-for="(d, idx) in smResult.dimensions" :key="idx" class="dim-row">
                <span>{{ d.name }}</span>
                <div class="dim-track"><i :style="{ width: d.score + '%' }"></i></div>
                <b>{{ d.score }}</b>
              </div>
            </div>
            <div class="match-two">
              <div class="match-block">
                <h4>💗 为什么合得来</h4>
                <p v-for="(r, i) in smResult.reasonsWhy || []" :key="i">{{ r }}</p>
                <p v-if="!(smResult.reasonsWhy || []).length">暂无分析</p>
              </div>
              <div class="match-block">
                <h4>🧩 可以磨合的点</h4>
                <p v-for="(r, i) in smResult.risks || []" :key="i">{{ r }}</p>
                <p v-if="!(smResult.risks || []).length">几乎没有磨合期，真难得！</p>
              </div>
            </div>
            <div class="match-block" v-if="(smResult.icebreakers || []).length">
              <h4>💬 开场白（点击复制）</h4>
              <button v-for="(s, i) in smResult.icebreakers" :key="i" class="ice-row" @click="copyIce(s)">
                <i>{{ i + 1 }}</i><span>{{ s }}</span><em>复制</em>
              </button>
            </div>
          </template>
        </div>
      </el-dialog>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { Search, Location } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import UserCard from '@/components/UserCard.vue'
import { getRecommendUsers, searchUsers } from '@/api/user'
import { getDictAll } from '@/api/dict'
import { soulMatch } from '@/api/ai'
import { useUserStore } from '@/stores/user'
import { applyLikedToUsers } from '@/utils/likeCache'

const userStore = useUserStore()
const userList = ref([])
const totalUsers = ref(0)
const loading = ref(false)
const page = ref(1)
const pageSize = 12
const hasMore = ref(true)
const peopleSection = ref(null)

const filter = reactive({ gender: '', city: '', ageRange: '', occupation: '', hobby: '' })
const quickFilters = [
  { label: '同城优先', patch: { city: '郑州' } },
  { label: '爱摄影', patch: { hobby: '摄影' } },
  { label: '爱旅行', patch: { hobby: '旅行' } },
  { label: '设计师', patch: { occupation: 'UI设计师' } }
]
const occupationOptions = ref([])
const hobbyOptions = ref([])

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const topUsers = computed(() => {
  if (userList.value.length) return userList.value.slice(0, 3)
  return mockUsers().slice(0, 3)
})
function firstChar(u) { return (u && u.nickname ? u.nickname : '?').trim().charAt(0).toUpperCase() }
function avatarOf(u) {
  const src = u && u.avatar
  if (!src) return ''
  if (src.startsWith('http') || src.startsWith('data:') || src.startsWith('/')) return src
  return '/' + src
}
function scrollToPeople() {
  if (peopleSection.value) peopleSection.value.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
function applyQuick(q) {
  Object.assign(filter, q.patch)
  loadUsers(true)
}

function setUserLikedById(userId, liked) {
  const target = userList.value.find(u => String(u && u.id) === String(userId))
  if (target) target.liked = !!liked
}
function onUserLiked(id) { setUserLikedById(id, true) }
function onUserUnliked(id) { setUserLikedById(id, false) }

async function loadUsers(reset = false) {
  if (reset) { page.value = 1; hasMore.value = true }
  if (!hasMore.value) return
  loading.value = true
  try {
    const params = {
      page: page.value,
      size: pageSize,
      gender: filter.gender || undefined,
      city: filter.city || undefined,
      occupation: filter.occupation || undefined,
      hobby: filter.hobby || undefined
    }
    if (filter.ageRange) {
      const [minStr, maxStr] = String(filter.ageRange).split('-')
      const min = parseInt(minStr, 10)
      const max = parseInt(maxStr, 10)
      if (!isNaN(min)) params.minAge = min
      if (!isNaN(max)) params.maxAge = max
    }
    const res = await getRecommendUsers(params)
    const list = res.data && res.data.records ? res.data.records : res.data || res.records || []
    applyLikedToUsers(list, userStore.userId)
    const total = res.data && res.data.total ? res.data.total : res.total || list.length
    totalUsers.value = total
    if (reset) userList.value = list
    else userList.value = userList.value.concat(list)
    hasMore.value = userList.value.length < total && list.length > 0
    if (list.length > 0) page.value++
  } catch (e) {
    if (reset) {
      const mocks = mockUsers()
      applyLikedToUsers(mocks, userStore.userId)
      userList.value = mocks
      totalUsers.value = mocks.length
    }
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  filter.gender = ''
  filter.city = ''
  filter.ageRange = ''
  filter.occupation = ''
  filter.hobby = ''
  loadUsers(true)
}

function mockUsers() {
  const names = ['林夕', '苏沐', '陈默', '夏安', '顾川', '温言', '江晚', '陆星', '南风', '白栀']
  const cities = ['郑州', '武汉', '北京', '上海', '杭州', '成都']
  const jobs = ['设计师', '程序员', '教师', '医生', '摄影师', '产品经理']
  const sigs = ['愿你成为自己的太阳，无需凭借谁的光。', '生活明朗，万物可爱。', '保持热爱，奔赴山海。', '有趣灵魂，认真生活。']
  return names.map((n, i) => ({
    id: 1000 + i, nickname: n, gender: i % 2 === 0 ? 2 : 1,
    age: 20 + (i % 10), city: cities[i % cities.length],
    occupation: jobs[i % jobs.length], signature: sigs[i % sigs.length], avatar: ''
  }))
}

async function loadDictOptions() {
  try {
    const res = await getDictAll()
    const data = res.data || res
    if (data && data.occupations) occupationOptions.value = data.occupations
    if (data && data.hobbies) hobbyOptions.value = data.hobbies
  } catch (e) { /* 字典失败不阻塞页面 */ }
}

// ========== 默契匹配 ==========
const smDialogVisible = ref(false)
const smLoading = ref(false)
const smTargetUser = ref(null)
const smResult = ref(null)
const smAnimatedScore = ref(0)

async function onSoulMatch(user) {
  if (!userStore.isLogin) { ElMessage.warning('请先登录'); return }
  smTargetUser.value = user
  smResult.value = null
  smAnimatedScore.value = 0
  smDialogVisible.value = true
  smLoading.value = true
  try {
    const res = await soulMatch(user.id, false)
    smResult.value = res && res.data ? res.data : null
    await nextTick()
    animateScore(smResult.value && smResult.value.totalScore ? smResult.value.totalScore : 0)
    if (smResult.value && smResult.value.usedCache) ElMessage.info('命中最近缓存，可点「重新生成」刷新')
  } catch (e) {
    ElMessage.error('匹配失败：' + (e.message || e))
  } finally {
    smLoading.value = false
  }
}
async function onRefreshSoulMatch() {
  if (!smTargetUser.value) return
  smLoading.value = true
  smAnimatedScore.value = 0
  try {
    const res = await soulMatch(smTargetUser.value.id, true)
    smResult.value = res && res.data ? res.data : null
    await nextTick()
    animateScore(smResult.value && smResult.value.totalScore ? smResult.value.totalScore : 0)
  } catch (e) {
    ElMessage.error('刷新失败：' + (e.message || e))
  } finally {
    smLoading.value = false
  }
}
function animateScore(target) {
  const t = Math.max(0, Math.min(100, parseInt(target) || 0))
  const start = performance.now()
  function step(now) {
    const p = Math.min(1, (now - start) / 850)
    smAnimatedScore.value = Math.round(t * (1 - Math.pow(1 - p, 3)))
    if (p < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}
async function copyIce(txt) {
  if (!txt) return
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) await navigator.clipboard.writeText(txt)
    else {
      const ta = document.createElement('textarea')
      ta.value = txt; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta)
    }
    ElMessage.success('已复制，快去打招呼吧')
  } catch (e) { ElMessage.warning('复制失败，请手动复制') }
}
function levelMeta(level) {
  const L = (level || '').trim()
  if (L.includes('灵魂伴侣') || L.includes('95')) return { emoji: '💘', label: '灵魂伴侣' }
  if (L.includes('天作之合')) return { emoji: '💕', label: '天作之合' }
  if (L.includes('一拍即合')) return { emoji: '✨', label: '一拍即合' }
  if (L.includes('友好相识')) return { emoji: '🌸', label: '友好相识' }
  return { emoji: '🌱', label: '有缘无分' }
}

onMounted(async () => {
  if (userStore.isLogin && !userStore.userInfo) userStore.fetchUserInfo()
  loadDictOptions()
  loadUsers(true)
})
</script>

<style lang="scss" scoped>
.home-page {
  --ink: #1f2a44;
  --muted: #7b849b;
  --line: #e8ecf5;
  --blue: #4c6fff;
  --pink: #ff7a9a;
  --paper: #ffffff;
  position: relative;
  min-height: 100vh;
  padding-bottom: 72px;
  color: var(--ink);
  background: linear-gradient(180deg, #f7f9ff 0%, #fbfcff 55%, #f6f8fd 100%);
  overflow: hidden;
}
.page-bg { position: absolute; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }
.blob { position: absolute; border-radius: 50%; filter: blur(90px); opacity: .55; }
.blob-a { width: 560px; height: 560px; left: -180px; top: -160px; background: #dce9ff; }
.blob-b { width: 520px; height: 520px; right: -160px; top: 60px; background: #ffe2ec; }
.blob-c { width: 480px; height: 480px; left: 42%; top: 620px; background: #e5e0ff; opacity: .35; }
.container, .hero, .filter-section, .people-section { position: relative; z-index: 1; }
.container { max-width: 1180px; margin: 0 auto; padding: 0 24px; }

/* Hero */
.hero { padding: 58px 0 14px; }
.hero-grid { display: grid; grid-template-columns: 1.15fr .85fr; gap: 56px; align-items: center; }
.eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 7px 14px; border-radius: 999px;
  background: rgba(76,111,255,.08); color: var(--blue);
  font-size: 12px; font-weight: 700; letter-spacing: .6px;
  i { width: 6px; height: 6px; background: var(--blue); border-radius: 50%; box-shadow: 0 0 0 4px rgba(76,111,255,.12); }
}
.hero h1 {
  margin: 20px 0 16px; font-size: 52px; line-height: 1.18; letter-spacing: -1px;
  font-weight: 800; color: var(--ink);
}
.hero h1 .hl { color: var(--pink); position: relative; }
.hero h1 .hl::after {
  content: ''; position: absolute; left: 2px; right: 2px; bottom: 4px; height: 9px;
  background: rgba(255,122,154,.18); border-radius: 6px; z-index: -1;
}
.hero-desc { margin: 0 0 26px; font-size: 15px; line-height: 1.85; color: var(--muted); max-width: 520px; }
.hero-actions { display: flex; gap: 12px; flex-wrap: wrap; }
.btn-primary, .btn-ghost {
  height: 44px; padding: 0 22px; border-radius: 12px; font-size: 14px; font-weight: 700;
  display: inline-flex; align-items: center; gap: 8px; cursor: pointer; text-decoration: none;
  transition: transform .25s ease, box-shadow .25s ease, background .25s ease;
}
.btn-primary { border: 0; color: #fff; background: linear-gradient(120deg, var(--blue), #6e8cff); box-shadow: 0 10px 24px -10px rgba(76,111,255,.7); }
.btn-ghost { border: 1px solid #dfe5f3; background: #fff; color: var(--ink); }
.btn-primary:hover, .btn-ghost:hover { transform: translateY(-2px); }
.btn-ghost:hover { border-color: var(--blue); color: var(--blue); }
.hero-notes { display: flex; flex-wrap: wrap; gap: 18px; margin-top: 28px; font-size: 12px; color: var(--muted); }
.hero-notes b { color: #35b37e; margin-right: 4px; }

/* 今日同频 */
.hero-showcase {
  background: rgba(255,255,255,.92); border: 1px solid #edf0f8; border-radius: 22px;
  padding: 22px; box-shadow: 0 24px 60px -30px rgba(43,62,120,.35); backdrop-filter: blur(10px);
}
.showcase-top { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px; }
.showcase-kicker { font-size: 10px; letter-spacing: 1.4px; color: #a3acc2; font-weight: 700; }
.showcase-top h3 { margin: 3px 0 0; font-size: 19px; color: var(--ink); }
.live-pill { display: inline-flex; align-items: center; gap: 6px; font-size: 11px; color: #35b37e; background: #eaf8f1; padding: 5px 10px; border-radius: 999px; }
.live-pill i { width: 6px; height: 6px; border-radius: 50%; background: #35b37e; }
.mini-list { display: flex; flex-direction: column; gap: 10px; }
.mini-item {
  display: grid; grid-template-columns: 44px 1fr auto; align-items: center; gap: 12px;
  padding: 10px 12px; border-radius: 14px; background: #f8faff; border: 1px solid #eef1f8;
  transition: transform .25s ease, background .25s ease;
}
.mini-item:hover { transform: translateX(3px); background: #fff; }
.mini-1 { margin-left: 14px; }
.mini-2 { margin-left: 28px; }
.mini-avatar { width: 44px; height: 44px; border-radius: 13px; overflow: hidden; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #dbe6ff, #ffdfe9); color: #5b6f9c; font-weight: 800; }
.mini-avatar img { width: 100%; height: 100%; object-fit: cover; }
.mini-info { min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.mini-info strong { font-size: 14px; color: var(--ink); }
.mini-info small { font-size: 11px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mini-score { font-size: 13px; font-weight: 800; color: var(--pink); }
.showcase-foot { display: flex; align-items: center; gap: 10px; margin-top: 16px; padding-top: 14px; border-top: 1px dashed #e8ecf5; font-size: 12px; color: var(--muted); }
.showcase-foot b { color: var(--blue); }
.face-row { display: flex; }
.face-row i { width: 24px; height: 24px; border-radius: 50%; border: 2px solid #fff; margin-right: -7px; display: flex; align-items: center; justify-content: center; font-size: 10px; font-style: normal; font-weight: 700; color: #fff; background: #8ea6ff; }
.face-row i:nth-child(2) { background: #ffa2b8; }
.face-row i:nth-child(3) { background: #76c7b5; }

/* 通用标题 */
.section-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; margin: 46px 0 18px; }
.kicker { display: block; font-size: 11px; font-weight: 800; letter-spacing: 1.2px; color: var(--blue); margin-bottom: 6px; }
.section-head h2 { margin: 0; font-size: 25px; color: var(--ink); letter-spacing: -.4px; }
.section-head p { margin: 7px 0 0; font-size: 13px; color: var(--muted); }
.section-hint { font-size: 12px; color: #a2aabd; }

/* 筛选 */
.filter-card { background: #fff; border: 1px solid #edf0f7; border-radius: 20px; padding: 22px; box-shadow: 0 16px 40px -28px rgba(43,62,120,.35); }
.filter-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)) auto; gap: 14px; align-items: end; }
.field { display: flex; flex-direction: column; gap: 7px; min-width: 0; }
.field > span { font-size: 12px; color: var(--muted); font-weight: 600; padding-left: 2px; }
.field :deep(.el-select__wrapper), .field :deep(.el-input__wrapper) { background: #f8faff !important; box-shadow: 0 0 0 1px #e8ecf5 inset !important; border-radius: 11px !important; }
.filter-btns { display: flex; gap: 8px; }
.btn-search, .btn-reset {
  height: 40px; border-radius: 11px; padding: 0 16px; font-size: 13px; font-weight: 700; cursor: pointer;
  display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; border: 0;
}
.btn-search { color: #fff; background: var(--blue); box-shadow: 0 8px 18px -8px rgba(76,111,255,.8); }
.btn-reset { color: var(--muted); background: #f4f6fb; border: 1px solid #e8ecf5; }
.btn-search:hover { background: #3d5ef0; }
.btn-reset:hover { color: var(--blue); border-color: #cfd9ff; }
.quick-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-top: 16px; padding-top: 14px; border-top: 1px solid #f0f2f8; font-size: 12px; color: var(--muted); }
.quick-row button { border: 1px solid #e8ecf5; background: #fafbff; color: #5f6b86; border-radius: 999px; padding: 5px 12px; font-size: 12px; cursor: pointer; }
.quick-row button:hover { border-color: var(--blue); color: var(--blue); background: #f2f5ff; }

/* 推荐 */
.people-section { scroll-margin-top: 76px; }
.people-head { margin-bottom: 22px; }
.count-pill { background: #fff; border: 1px solid #e9edf6; border-radius: 999px; padding: 8px 16px; font-size: 12px; color: var(--blue); font-weight: 700; }
.user-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; min-height: 240px; }
.empty-box { grid-column: 1 / -1; background: #fff; border: 1px dashed #dde4f2; border-radius: 18px; padding: 56px 20px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 8px; color: var(--muted); }
.empty-icon { font-size: 32px; }
.empty-box strong { color: var(--ink); font-size: 16px; }
.empty-box button { margin-top: 10px; border: 0; background: var(--blue); color: #fff; border-radius: 10px; padding: 8px 18px; cursor: pointer; }
.load-more { text-align: center; margin-top: 30px; }
.load-more button { border: 1px solid #e4e9f4; background: #fff; color: var(--ink); border-radius: 999px; padding: 11px 26px; font-size: 13px; font-weight: 700; cursor: pointer; }
.load-more button:hover { border-color: var(--blue); color: var(--blue); }

@media (max-width: 1180px) { .user-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 1023px) {
  .hero-grid { grid-template-columns: 1fr; gap: 30px; }
  .hero h1 { font-size: 42px; }
  .hero-showcase { max-width: 560px; }
  .filter-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .filter-btns { grid-column: 1 / -1; }
}
@media (max-width: 767px) {
  .container { padding: 0 16px; }
  .hero { padding-top: 36px; }
  .hero h1 { font-size: 34px; }
  .filter-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .user-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
  .section-head { align-items: flex-start; flex-direction: column; gap: 10px; }
}
@media (max-width: 479px) {
  .hero h1 { font-size: 29px; }
  .hero-notes { gap: 10px; }
  .filter-grid { grid-template-columns: 1fr; }
  .user-grid { grid-template-columns: 1fr; }
}
</style>

<style lang="scss">
.match-dialog {
  border-radius: 20px !important;
  overflow: hidden;
  background: #fff !important;
  color: #1f2a44;
}
.match-dialog .el-dialog__header { padding: 0 !important; margin: 0 !important; }
.match-dialog .el-dialog__body { padding: 0 !important; max-height: 80vh; overflow-y: auto; }
.match-head { display: flex; justify-content: space-between; align-items: center; padding: 18px 22px; background: linear-gradient(120deg, #eef3ff, #fff0f4); border-bottom: 1px solid #edf0f7; }
.match-head strong { font-size: 16px; display: block; }
.match-head span { font-size: 12px; color: #7b849b; }
.match-close { border: 0; background: #fff; width: 30px; height: 30px; border-radius: 50%; cursor: pointer; font-size: 20px; color: #7b849b; }
.match-body { padding: 20px 22px 24px !important; }
.match-loading { display: flex; align-items: center; gap: 16px; padding: 48px 0; justify-content: center; color: #7b849b; font-size: 13px; }
.match-loading i { width: 38px; height: 38px; border: 3px solid #e8ecf5; border-top-color: #4c6fff; border-radius: 50%; animation: mf-spin 1s linear infinite; }
@keyframes mf-spin { to { transform: rotate(360deg); } }
.match-score-row { display: flex; gap: 20px; align-items: center; margin-bottom: 18px; }
.score-badge { width: 112px; height: 112px; flex: 0 0 112px; border-radius: 50%; background: linear-gradient(135deg, #eaf0ff, #ffeaf0); display: flex; flex-direction: column; align-items: center; justify-content: center; }
.score-badge b { font-size: 34px; line-height: 1; color: #4c6fff; }
.score-badge span { font-size: 12px; color: #7b849b; }
.score-badge small { font-size: 11px; color: #a2aabd; margin-top: 3px; }
.match-level { flex: 1; min-width: 0; }
.match-level strong { font-size: 18px; }
.match-level p { margin: 8px 0; font-size: 13px; line-height: 1.7; color: #6b7386; }
.match-level button { border: 0; background: #eef3ff; color: #4c6fff; border-radius: 8px; padding: 6px 12px; font-size: 12px; cursor: pointer; }
.match-block { background: #f8faff; border: 1px solid #edf0f7; border-radius: 14px; padding: 14px 16px; margin-bottom: 12px; min-width: 0; }
.match-block h4 { margin: 0 0 10px; font-size: 13px; color: #1f2a44; }
.match-block p { margin: 0 0 6px; font-size: 12px; color: #6b7386; line-height: 1.65; }
.match-two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.dim-row { display: grid; grid-template-columns: 64px 1fr 28px; align-items: center; gap: 10px; margin-bottom: 8px; font-size: 12px; color: #6b7386; }
.dim-track { height: 7px; border-radius: 999px; background: #e8ecf5; overflow: hidden; }
.dim-track i { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #4c6fff, #ff7a9a); }
.dim-row b { color: #4c6fff; text-align: right; }
.ice-row { width: 100%; display: flex; align-items: center; gap: 10px; border: 0; background: #fff; border: 1px solid #e8ecf5; border-radius: 10px; padding: 9px 12px; margin-bottom: 8px; cursor: pointer; text-align: left; }
.ice-row i { width: 20px; height: 20px; border-radius: 50%; background: #eef3ff; color: #4c6fff; font-size: 11px; font-style: normal; display: flex; align-items: center; justify-content: center; flex: 0 0 20px; }
.ice-row span { flex: 1; font-size: 12px; color: #4a5470; }
.ice-row em { font-size: 11px; color: #4c6fff; font-style: normal; }
@media (max-width: 767px) {
  .match-two { grid-template-columns: 1fr; }
  .match-score-row { flex-direction: column; text-align: center; }
}
</style>
