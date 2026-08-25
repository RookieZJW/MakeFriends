<template>
  <div class="home-view">
    <!-- ========== 全局背景：深空星野 + 极光幔 + 流动星座 ========== -->
    <div class="cosmos-bg" aria-hidden="true">
      <!-- 深空渐变基底 -->
      <div class="cosmos-base"></div>
      <!-- 极光幔（左右两大霓虹云团） -->
      <div class="aurora aurora-left"></div>
      <div class="aurora aurora-right"></div>
      <!-- 网格参考线（极淡科技感） -->
      <div class="grid-lines"></div>
      <!-- 静态星点层 -->
      <div class="star-field">
        <span
          v-for="s in staticStars"
          :key="'st'+s.i"
          class="star"
          :style="'top:'+s.top+'%;left:'+s.left+'%;width:'+s.size+'px;height:'+s.size+'px;opacity:'+s.op+';animation-delay:'+s.delay+'s'"
        ></span>
      </div>
      <!-- Hero 星座连线 SVG -->
      <svg class="constellation-map" viewBox="0 0 1600 600" preserveAspectRatio="none" aria-hidden="true">
        <defs>
          <radialGradient id="nodeGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" :stop-color="'var(--mf-neon-cyan)'" stop-opacity="0.95" />
            <stop offset="100%" :stop-color="'var(--mf-neon-cyan)'" stop-opacity="0" />
          </radialGradient>
          <linearGradient id="lineA" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" :stop-color="'var(--mf-neon-blue)'" stop-opacity="0.15" />
            <stop offset="50%" :stop-color="'var(--mf-neon-purple)'" stop-opacity="0.55" />
            <stop offset="100%" :stop-color="'var(--mf-neon-pink)'" stop-opacity="0.15" />
          </linearGradient>
          <linearGradient id="lineB" x1="0%" y1="100%" x2="100%" y2="0%">
            <stop offset="0%" :stop-color="'var(--mf-neon-cyan)'" stop-opacity="0.45" />
            <stop offset="100%" :stop-color="'var(--mf-neon-purple)'" stop-opacity="0.1" />
          </linearGradient>
        </defs>
        <!-- 星座连线 -->
        <g class="conn-lines" stroke="url(#lineA)" stroke-width="1" fill="none">
          <path d="M120,120 L280,90 L420,180 L560,140 L720,230" class="draw-line dl1" />
          <path d="M880,80  L1020,150 L1180,110 L1340,220 L1480,160" class="draw-line dl2" />
          <path d="M200,420 L360,360 L520,460 L700,400" class="draw-line dl3" />
          <path d="M960,440 L1120,380 L1280,470 L1440,410" class="draw-line dl4" />
        </g>
        <g class="conn-lines" stroke="url(#lineB)" stroke-width="0.8" fill="none" opacity="0.7">
          <path d="M280,90 L360,360 M560,140 L520,460 M1020,150 L960,440 M1340,220 L1280,470" class="draw-line dl5" />
        </g>
        <!-- 节点星点 -->
        <g class="node-stars">
          <circle cx="120" cy="120" r="3" fill="var(--mf-neon-pink)" />
          <circle cx="280" cy="90"  r="4" fill="var(--mf-neon-purple)" />
          <circle cx="420" cy="180" r="3" fill="var(--mf-neon-blue)" />
          <circle cx="560" cy="140" r="5" fill="var(--mf-neon-cyan)" />
          <circle cx="720" cy="230" r="3" fill="var(--mf-neon-pink)" />
          <circle cx="880" cy="80"  r="3" fill="var(--mf-neon-cyan)" />
          <circle cx="1020" cy="150" r="4" fill="var(--mf-neon-blue)" />
          <circle cx="1180" cy="110" r="3" fill="var(--mf-neon-purple)" />
          <circle cx="1340" cy="220" r="5" fill="var(--mf-neon-pink)" />
          <circle cx="1480" cy="160" r="3" fill="var(--mf-neon-cyan)" />
          <circle cx="200" cy="420" r="3" fill="var(--mf-neon-blue)" />
          <circle cx="360" cy="360" r="4" fill="var(--mf-neon-purple)" />
          <circle cx="520" cy="460" r="3" fill="var(--mf-neon-pink)" />
          <circle cx="700" cy="400" r="5" fill="var(--mf-neon-cyan)" />
          <circle cx="960" cy="440" r="3" fill="var(--mf-neon-purple)" />
          <circle cx="1120" cy="380" r="4" fill="var(--mf-neon-blue)" />
          <circle cx="1280" cy="470" r="3" fill="var(--mf-neon-cyan)" />
          <circle cx="1440" cy="410" r="5" fill="var(--mf-neon-pink)" />
        </g>
      </svg>
      <!-- 流星层 -->
      <div class="meteor-layer">
        <span
          v-for="m in meteors"
          :key="'m'+m.i"
          class="meteor"
          :style="'top:'+m.top+'%;left:'+m.left+'%;animation-delay:'+m.delay+'s;animation-duration:'+m.dur+'s;--len:'+m.len+'px;'"
        ></span>
      </div>
    </div>

    <!-- ========== Hero: 星座相遇 ========== -->
    <section class="hero">
      <div class="hero-inner mf-container">
        <!-- 左侧：品牌宣言 -->
        <div class="hero-text">
          <div class="hero-brand-tag">
            <span class="dot"></span> MEETURE · 未来相遇
          </div>
          <h1 class="hero-title">
            在<span class="w1"> 亿万星轨 </span>中
            <br />
            找到<span class="w2">同频</span>的<span class="w3">灵魂</span>
          </h1>
          <p class="hero-desc">{{ greeting }}，{{ userStore.nickname }} · 今天也是与美好相遇的好日子 ✦</p>
          <div class="hero-tags">
            <span class="tag tag-veri">
              <svg viewBox="0 0 24 24" fill="none"><path d="M12 2l3 6 6 1-4.5 4.5L18 20l-6-3-6 3 1.5-6.5L3 9l6-1z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
              真人认证
            </span>
            <span class="tag tag-ai">
              <svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="4" stroke="currentColor" stroke-width="1.5"/><path d="M12 2v3M12 19v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M2 12h3M19 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
              AI 灵魂匹配
            </span>
            <span class="tag tag-lock">
              <svg viewBox="0 0 24 24" fill="none"><rect x="4" y="11" width="16" height="10" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M8 11V8a4 4 0 018 0v3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
              端到端加密
            </span>
          </div>
          <!-- 数据小条 -->
          <div class="hero-stats">
            <div class="stat">
              <div class="stat-num">128K<span>+</span></div>
              <div class="stat-label">真实用户</div>
            </div>
            <div class="stat-sep"></div>
            <div class="stat">
              <div class="stat-num">42K<span>+</span></div>
              <div class="stat-label">成功配对</div>
            </div>
            <div class="stat-sep"></div>
            <div class="stat">
              <div class="stat-num">98<span>%</span></div>
              <div class="stat-label">好评度</div>
            </div>
          </div>
        </div>
        <!-- 右侧：用户头像行星 + 环绕粒子 -->
        <div class="hero-illu">
          <!-- 外圈轨道环组 -->
          <div class="orbit orbit-1"></div>
          <div class="orbit orbit-2"></div>
          <div class="orbit orbit-3"></div>
          <!-- 轨道卫星点 -->
          <span class="sat sat-1">✦</span>
          <span class="sat sat-2">✧</span>
          <span class="sat sat-3">✦</span>
          <span class="sat sat-4">·</span>
          <span class="sat sat-5">·</span>
          <!-- 中央行星（头像） -->
          <div class="planet-wrap">
            <div class="planet-halo"></div>
            <div class="planet-ring planet-ring-1"></div>
            <div class="planet-ring planet-ring-2"></div>
            <div class="planet-core">
              <img
                v-if="userStore.avatar"
                class="planet-img"
                :src="resolveAvatarSrc(userStore.avatar)"
                :alt="userStore.nickname"
              />
              <div v-else class="planet-fallback">
                {{ avatarInitial }}
              </div>
            </div>
          </div>
          <!-- 漂浮小图标：性别/AI/城市 -->
          <div class="chip chip-user">
            <span class="chip-ic">🌟</span>
            <span>{{ userStore.nickname || '探索者' }}</span>
          </div>
          <div class="chip chip-ai">
            <span class="chip-ic">✨</span>
            <span>AI 为你寻缘中</span>
          </div>
        </div>
      </div>
      <!-- 底部过渡波浪（连接 Hero 和内容区） -->
      <div class="hero-waves" aria-hidden="true">
        <svg viewBox="0 0 1440 120" preserveAspectRatio="none">
          <path
            d="M0,64 C240,110 480,18 720,50 C960,82 1200,110 1440,64 L1440,120 L0,120 Z"
            fill="var(--mf-surface-soft)"
            opacity="0.55"
          />
          <path
            d="M0,88 C320,52 640,116 960,78 C1120,58 1280,50 1440,82 L1440,120 L0,120 Z"
            fill="var(--mf-surface-soft)"
          />
        </svg>
      </div>
    </section>

    <!-- ========== 筛选条：轨道舱 ========== -->
    <div class="filter-zone mf-container">
      <div class="filter-pod">
        <div class="pod-glow"></div>
        <div class="pod-inner">
          <div class="pod-title">
            <svg viewBox="0 0 24 24" fill="none" class="pod-ic"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="1.5"/><path d="M21 21l-4.35-4.35" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
            <span>筛选你想遇见的人</span>
          </div>
          <div class="filter-row">
            <div class="f-cell">
              <span class="f-label">性别</span>
              <el-select v-model="filter.gender" placeholder="不限" clearable size="large" style="width:100%">
                <el-option label="小哥哥" :value="1" />
                <el-option label="小仙女" :value="2" />
              </el-select>
            </div>
            <div class="f-cell">
              <span class="f-label">城市</span>
              <el-input v-model="filter.city" placeholder="输入城市" clearable size="large" :prefix-icon="Location" />
            </div>
            <div class="f-cell">
              <span class="f-label">年龄</span>
              <el-select v-model="filter.ageRange" placeholder="不限" clearable size="large" style="width:100%">
                <el-option label="18-25岁" value="18-25" />
                <el-option label="26-30岁" value="26-30" />
                <el-option label="31-35岁" value="31-35" />
                <el-option label="35岁以上" value="35-99" />
              </el-select>
            </div>
            <div class="f-cell">
              <span class="f-label">职业</span>
              <el-select v-model="filter.occupation" placeholder="不限" clearable size="large" style="width:100%" filterable>
                <el-option v-for="o in occupationOptions" :key="o.name" :label="o.name" :value="o.name" />
              </el-select>
            </div>
            <div class="f-cell">
              <span class="f-label">爱好</span>
              <el-select v-model="filter.hobby" placeholder="不限" clearable size="large" style="width:100%" filterable>
                <el-option v-for="h in hobbyOptions" :key="h.name" :label="h.name" :value="h.name" />
              </el-select>
            </div>
            <button class="btn-search" @click="loadUsers(true)">
              <el-icon class="b-ic"><Search /></el-icon>
              <span>开始匹配</span>
            </button>
            <button class="btn-reset" @click="resetFilter">
              <span>重置</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- ========== 用户推荐：不对称 Bento Grid ========== -->
    <div class="rec-zone mf-container">
      <div class="rec-head">
        <div class="rec-head-left">
          <div class="bar-mark"></div>
          <div>
            <h2 class="rec-title">星海中的同频者</h2>
            <p class="rec-sub">AI 根据你的性格、兴趣与价值观，为你挑选了这些有趣的灵魂</p>
          </div>
        </div>
        <div class="rec-count">
          <div class="rc-num">{{ userList.length }}</div>
          <div class="rc-label">位同频者等你相遇</div>
        </div>
      </div>


      <div v-loading="loading" class="bento-grid">
        <template v-for="(u, idx) in userList" :key="u.id">
          <div class="bento-cell">
            <UserCard
              :user="u"
              class="card-inner"
              @liked="onUserLiked"
              @unliked="onUserUnliked"
              @soulMatch="onSoulMatch"
            />
          </div>
        </template>
        <div v-if="!loading && userList.length === 0" class="empty-state">
          <div class="empty-planet">
            <div class="ep-ring"></div>
            <div class="ep-core">🔍</div>
          </div>
          <p class="empty-title">这片星域暂时安静</p>
          <p class="empty-desc">换个筛选条件，说不定下一秒就遇到对的人 ✦</p>
        </div>
      </div>

      <div class="load-more" v-if="hasMore && !loading">
        <button class="btn-load" @click="loadUsers()">
          <span>继续探索星域</span>
          <svg viewBox="0 0 24 24" fill="none" class="ld-ic"><path d="M12 5v14M5 12l7 7 7-7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </button>
      </div>
    </div>

    <!-- ========== AI 灵魂匹配结果弹窗 ========== -->
    <Teleport to="body">
      <el-dialog
        v-model="smDialogVisible"
        :title="''"
        width="min(680px, 94vw)"
        :close-on-click-modal="false"
        class="soul-match-dialog"
        destroy-on-close
        top="5vh"
      >
        <template #header="{ close }">
          <div class="sm-header">
            <div class="sm-header-text">
              <div class="sm-title">
                <span class="sm-spark">✦</span>
                <span>AI 灵魂匹配分析</span>
              </div>
              <div class="sm-sub" v-if="smTargetUser">
                正在测算你与 <b>{{ smTargetUser.nickname || 'TA' }}</b> 的星轨契合度...
              </div>
            </div>
            <button class="sm-close" @click="close" aria-label="关闭">
              <svg viewBox="0 0 24 24" fill="none"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
            </button>
          </div>
        </template>

        <div v-loading="smLoading" class="sm-body">
          <!-- Loading 骨架 -->
          <template v-if="smLoading && !smResult">
            <div class="sm-loading-wrap">
              <div class="sm-ring-skeleton"></div>
              <p class="sm-loading-tip">DeepSeek 正在深度分析你们的灵魂轨迹...</p>
              <p class="sm-loading-sub">结合兴趣、性格、价值观、城市多维度测算</p>
            </div>
          </template>

          <template v-else-if="smResult">
            <!-- 顶部：分数环 + 等级 -->
            <div class="sm-top">
              <!-- 环形分数 SVG -->
              <div class="score-ring-wrap">
                <svg class="score-ring" viewBox="0 0 220 220">
                  <defs>
                    <linearGradient id="srgrad2" x1="0%" y1="0%" x2="100%" y2="100%">
                      <stop offset="0%" :stop-color="levelMeta(smResult.level).ring[0]" />
                      <stop offset="100%" :stop-color="levelMeta(smResult.level).ring[1]" />
                    </linearGradient>
                  </defs>
                  <circle cx="110" cy="110" r="92" fill="none" stroke="rgba(148,163,184,0.18)" stroke-width="14" />
                  <circle
                    cx="110" cy="110" r="92" fill="none"
                    stroke="url(#srgrad2)"
                    stroke-width="14" stroke-linecap="round"
                    transform="rotate(-90 110 110)"
                    :stroke-dasharray="578.05"
                    :stroke-dashoffset="578.05 * (1 - smAnimatedScore / 100)"
                    style="transition: stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1)"
                  />
                </svg>
                <div class="score-inner">
                  <div class="score-num">{{ smAnimatedScore }}</div>
                  <div class="score-suffix">分 · 契合度</div>
                </div>
              </div>
              <!-- 等级卡片 -->
              <div class="level-card" :style="'--bar:' + levelMeta(smResult.level).bar">
                <div class="level-top">
                  <div class="level-emoji">{{ levelMeta(smResult.level).emoji }}</div>
                  <div class="level-name">{{ levelMeta(smResult.level).label }}</div>
                </div>
                <div class="level-summary">{{ smResult.summary }}</div>
                <button v-if="!smLoading" class="refresh-btn" @click="onRefreshSoulMatch">
                  <el-icon><RefreshRight /></el-icon>重新生成
                </button>
              </div>
            </div>

            <!-- 4 维度条 -->
            <div class="dims-card" v-if="smResult.dimensions && smResult.dimensions.length">
              <div class="card-title">📊 匹配维度分析</div>
              <div class="dim-list">
                <div v-for="(d, idx) in smResult.dimensions" :key="idx" class="dim-item">
                  <div class="dim-head">
                    <span class="dim-name">{{ d.name }}</span>
                    <span class="dim-score" :style="'color:' + (d.score >= 80 ? 'var(--mf-neon-pink)' : d.score >= 65 ? 'var(--mf-neon-blue)' : 'var(--mf-text-soft)')">
                      {{ d.score }}分
                    </span>
                  </div>
                  <div class="dim-bar">
                    <div
                      class="dim-fill"
                      :style="'width:' + d.score + '%; background: linear-gradient(90deg,'
                        + (d.score >= 80 ? '#FF9EB5,#F08DA5' : d.score >= 65 ? '#8DB5F9,#5B8DEF' : '#C9D4EA,#8B9BB5') + ')'"
                    ></div>
                  </div>
                  <div class="dim-reason">{{ d.reason }}</div>
                </div>
              </div>
            </div>

            <!-- 两列：契合理由 + 磨合风险 -->
            <div class="two-col">
              <div class="col-card reasons-card">
                <div class="card-title">💖 为什么合得来</div>
                <ul v-if="smResult.reasonsWhy && smResult.reasonsWhy.length">
                  <li v-for="(r, i) in smResult.reasonsWhy" :key="i">{{ r }}</li>
                </ul>
                <p v-else class="empty-p">暂无分析</p>
              </div>
              <div class="col-card risks-card">
                <div class="card-title">🧩 需要磨合的点</div>
                <ul v-if="smResult.risks && smResult.risks.length">
                  <li v-for="(r, i) in smResult.risks" :key="i">{{ r }}</li>
                </ul>
                <p v-else class="empty-p">你们几乎没有磨合期，真难得！</p>
              </div>
            </div>

            <!-- 破冰话术 -->
            <div class="ice-card" v-if="smResult.icebreakers && smResult.icebreakers.length">
              <div class="card-title">💬 专属开场白（点击复制）</div>
              <div class="ice-list">
                <div
                  v-for="(s, i) in smResult.icebreakers"
                  :key="i"
                  class="ice-item"
                  @click="copyIce(s)"
                >
                  <span class="ice-idx">{{ i + 1 }}</span>
                  <span class="ice-text">{{ s }}</span>
                  <span class="ice-cp">复制</span>
                </div>
              </div>
              <div v-if="smResult.suggestFirstTopic" class="suggest-topic">
                <span class="topic-label">🌟 首聊话题推荐</span>
                <span class="topic-text">{{ smResult.suggestFirstTopic }}</span>
              </div>
            </div>

            <!-- 缓存提示 -->
            <div v-if="smResult.usedCache" class="cache-tip">
              ⚡ 本结果来自最近 1 小时内缓存，点击右上角「重新生成」可刷新。
            </div>
          </template>
        </div>
      </el-dialog>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { Search, Location, RefreshRight } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import UserCard from '@/components/UserCard.vue'
import { getRecommendUsers, searchUsers } from '@/api/user'
import { getDictAll } from '@/api/dict'
import { soulMatch } from '@/api/ai'
import { useUserStore } from '@/stores/user'
import { applyLikedToUsers } from '@/utils/likeCache'

// ========== 星空装饰数据（静态生成，纯视觉） ==========
const staticStars = Array.from({ length: 80 }, (_, i) => ({
  i,
  top: Math.random() * 100,
  left: Math.random() * 100,
  size: Math.random() < 0.7 ? 1 : Math.random() < 0.9 ? 2 : 3,
  op: 0.3 + Math.random() * 0.6,
  delay: Math.random() * 4
}))
const meteors = Array.from({ length: 6 }, (_, i) => ({
  i,
  top: Math.random() * 40,
  left: Math.random() * 100,
  delay: i * 2.3 + Math.random() * 2,
  dur: 2.8 + Math.random() * 2,
  len: 120 + Math.floor(Math.random() * 160)
}))



const userStore = useUserStore()
const userList = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = 12
const hasMore = ref(true)

const filter = reactive({
  gender: '',
  city: '',
  ageRange: '',
  occupation: '',
  hobby: ''
})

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

const avatarInitial = computed(() => {
  const n = userStore.nickname || 'U'
  return n.trim().charAt(0).toUpperCase()
})
function resolveAvatarSrc(src) {
  if (!src) return ''
  if (src.startsWith('http') || src.startsWith('data:')) return src
  if (src.startsWith('/')) return src
  return '/' + src
}

function setUserLikedById(userId, liked) {
  const uid = String(userId)
  const target = userList.value.find(u => String(u && u.id) === uid)
  if (target) target.liked = !!liked
}
function onUserLiked(userId) { setUserLikedById(userId, true) }
function onUserUnliked(userId) { setUserLikedById(userId, false) }

async function loadUsers(reset = false) {
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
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
    if (reset) {
      userList.value = list
    } else {
      userList.value = userList.value.concat(list)
    }
    hasMore.value = userList.value.length < total && list.length > 0
    if (list.length > 0) page.value++
  } catch (e) {
    if (reset) {
      const mocks = mockUsers()
      applyLikedToUsers(mocks, userStore.userId)
      userList.value = mocks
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
  const names = ['林夕', '苏沐', '陈默', '夏安', '顾川', '温言', '江晚', '陆星', '南风', '白栀', '余笙', '乔伊']
  const cities = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京']
  const jobs = ['设计师', '程序员', '教师', '医生', '摄影师', '产品经理', '运营', '插画师']
  const sigs = ['愿你成为自己的太阳，无需凭借谁的光。', '生活明朗，万物可爱。', '保持热爱，奔赴山海。', '有趣灵魂，认真生活。', '愿有岁月可回首。', '做个温柔的普通人。']
  return names.slice(0, 10).map((n, i) => ({
    id: 1000 + i,
    nickname: n,
    gender: i % 2 === 0 ? 2 : 1,
    age: 20 + (i % 12),
    city: cities[i % cities.length],
    occupation: jobs[i % jobs.length],
    signature: sigs[i % sigs.length],
    avatar: ''
  }))
}

async function loadDictOptions() {
  try {
    const res = await getDictAll()
    const data = res.data || res
    if (data && data.occupations) {
      occupationOptions.value = data.occupations
    }
    if (data && data.hobbies) {
      hobbyOptions.value = data.hobbies
    }
  } catch (e) {
  }
}

// ========== AI 灵魂匹配 ==========
const smDialogVisible = ref(false)
const smLoading = ref(false)
const smTargetUser = ref(null)
const smResult = ref(null)
const smAnimatedScore = ref(0)
async function onSoulMatch(user) {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录')
    return
  }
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
    if (smResult.value && smResult.value.usedCache) {
      ElMessage.info('已命中缓存，点击「刷新」可重新分析')
    }
  } catch (e) {
    ElMessage.error('AI 匹配失败：' + (e.message || e))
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
    ElMessage.success('已重新生成匹配分析')
  } catch (e) {
    ElMessage.error('刷新失败：' + (e.message || e))
  } finally {
    smLoading.value = false
  }
}
function animateScore(target) {
  const t = Math.max(0, Math.min(100, parseInt(target) || 0))
  const dur = 900
  const start = performance.now()
  function step(now) {
    const p = Math.min(1, (now - start) / dur)
    const ease = 1 - Math.pow(1 - p, 3)
    smAnimatedScore.value = Math.round(t * ease)
    if (p < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}
async function copyIce(txt) {
  if (!txt) return
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(txt)
    } else {
      const ta = document.createElement('textarea')
      ta.value = txt; document.body.appendChild(ta)
      ta.select(); document.execCommand('copy'); document.body.removeChild(ta)
    }
    ElMessage.success('已复制开场白，快去聊天吧！')
  } catch (e) {
    ElMessage.warning('复制失败，请手动复制')
  }
}
function levelMeta(level) {
  const L = (level || '').trim()
  if (L.includes('灵魂伴侣') || L.includes('95')) return { emoji: '💘', bar: '#FF6B9D', ring: ['#FF6B9D', '#E23A6A'], label: '灵魂伴侣' }
  if (L.includes('天作之合')) return { emoji: '💕', bar: '#F08DA5', ring: ['#FF8FA8', '#F08DA5'], label: '天作之合' }
  if (L.includes('一拍即合')) return { emoji: '✨', bar: '#5B8DEF', ring: ['#7FA6F5', '#5B8DEF'], label: '一拍即合' }
  if (L.includes('友好相识')) return { emoji: '🌸', bar: '#7C9EFF', ring: ['#A5C4FF', '#7C9EFF'], label: '友好相识' }
  return { emoji: '🌱', bar: '#8B9BB5', ring: ['#B6C2D6', '#8B9BB5'], label: '有缘无分' }
}

onMounted(async () => {
  if (userStore.isLogin && !userStore.userInfo) {
    userStore.fetchUserInfo()
  }
  loadDictOptions()
  loadUsers(true)
})
</script>

<style lang="scss" scoped>
/* =====================================================
   Meeture 首页 - 深夜宇宙·星轨相遇
   ===================================================== */
.home-view {
  position: relative;
  z-index: 2;
  padding-bottom: 60px;
  overflow-x: hidden;
}

/* ========== 1. 深空背景 ========== */
.cosmos-bg {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  overflow: hidden;
}
.cosmos-base {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(1200px 800px at 20% 0%, var(--mf-deep-2) 0%, var(--mf-deep-1) 50%, var(--mf-deep-0) 100%);
}
.aurora {
  position: absolute;
  width: 900px; height: 900px;
  border-radius: 50%;
  filter: blur(140px);
  opacity: 0.55;
  animation: aurora-breath 16s ease-in-out infinite;
}
.aurora-left {
  top: -260px; left: -200px;
  background: radial-gradient(circle, var(--mf-neon-blue) 0%, transparent 65%);
}
.aurora-right {
  top: -180px; right: -240px;
  background: radial-gradient(circle, var(--mf-neon-purple) 0%, transparent 65%);
  animation-delay: -8s;
}
@keyframes aurora-breath {
  0%, 100% { transform: scale(1) translate(0, 0); opacity: 0.5; }
  50%      { transform: scale(1.08) translate(20px, -10px); opacity: 0.72; }
}
/* 科技感网格 */
.grid-lines {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(91,141,239,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(91,141,239,0.05) 1px, transparent 1px);
  background-size: 48px 48px;
  mask-image: radial-gradient(ellipse at center, #000 0%, transparent 80%);
  -webkit-mask-image: radial-gradient(ellipse at center, #000 0%, transparent 80%);
}
/* 静态星点 */
.star-field { position: absolute; inset: 0; }
.star {
  position: absolute;
  border-radius: 50%;
  background: rgba(22, 26, 52, 0.75);
  box-shadow: 0 0 4px rgba(255,255,255,0.8);
  animation: star-twinkle 3.2s ease-in-out infinite;
}
@keyframes star-twinkle {
  0%, 100% { opacity: 0.2; transform: scale(0.8); }
  50%      { opacity: 1;   transform: scale(1.2); }
}
/* 星座 SVG */
.constellation-map {
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 600px;
  opacity: 0.8;
}
.draw-line {
  stroke-dasharray: 2000;
  stroke-dashoffset: 2000;
  animation: draw-line 6s cubic-bezier(0.6, 0, 0.2, 1) forwards;
}
.dl1 { animation-delay: 0.2s; }
.dl2 { animation-delay: 0.8s; }
.dl3 { animation-delay: 1.6s; }
.dl4 { animation-delay: 2.2s; }
.dl5 { animation-delay: 2.8s; }
@keyframes draw-line {
  to { stroke-dashoffset: 0; }
}
.node-stars circle {
  filter: drop-shadow(0 0 4px currentColor);
  animation: node-pulse 4s ease-in-out infinite;
}
.node-stars circle:nth-child(3n) { animation-delay: -1s; }
.node-stars circle:nth-child(3n+2) { animation-delay: -2s; }
@keyframes node-pulse {
  0%, 100% { opacity: 0.7; }
  50%      { opacity: 1;   }
}
/* 流星 */
.meteor-layer { position: absolute; inset: 0; overflow: hidden; }
.meteor {
  position: absolute;
  width: 2px; height: 2px;
  background: linear-gradient(180deg, rgba(10, 12, 28, 0) 0%, rgba(10, 12, 28, 0.6) 100%);
  border-radius: 2px;
  transform: rotate(-35deg);
  animation: meteor-fall linear infinite;
  opacity: 0;
}
.meteor::before {
  content: '';
  position: absolute;
  top: 0; right: 0;
  width: var(--len, 160px); height: 2px;
  background: linear-gradient(-90deg, transparent, rgba(255,255,255,0.9));
  transform: translateX(100%);
  border-radius: 2px;
}
@keyframes meteor-fall {
  0%   { opacity: 0; transform: rotate(-35deg) translate(-20px, -20px); }
  10%  { opacity: 1; }
  100% { opacity: 0; transform: rotate(-35deg) translate(600px, 600px); }
}

/* ========== 2. Hero 星座相遇 ========== */
.hero {
  position: relative;
  padding: 60px 0 0;
  min-height: 520px;
}
.hero-inner {
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  align-items: center;
  gap: 48px;
  padding-bottom: 100px;
}
.hero-text {
  position: relative;
  animation: hero-text-in 0.9s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
@keyframes hero-text-in {
  from { opacity: 0; transform: translateY(28px); }
  to   { opacity: 1; transform: translateY(0); }
}
.hero-brand-tag {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: rgba(91,141,239,0.12);
  border: 1px solid rgba(91,141,239,0.25);
  font-size: 12px; font-weight: 600;
  color: var(--mf-neon-cyan);
  letter-spacing: 1.5px;
  text-transform: uppercase;
  margin-bottom: 22px;
  backdrop-filter: blur(8px);
}
.hero-brand-tag .dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--mf-neon-cyan);
  box-shadow: 0 0 8px var(--mf-neon-cyan);
  animation: live-dot 1.6s ease-in-out infinite;
}
@keyframes live-dot {
  0%, 100% { opacity: 1; transform: scale(1); }
  50%      { opacity: 0.5; transform: scale(0.7); }
}
.hero-title {
  font-size: 56px;
  font-weight: 800;
  line-height: 1.15;
  margin: 0 0 22px;
  color: #fff;
  letter-spacing: -0.5px;
}
.hero-title .w1,
.hero-title .w2,
.hero-title .w3 {
  background: var(--mf-grad-brand);
  -webkit-background-clip: text; background-clip: text; color: transparent;
  filter: drop-shadow(0 2px 16px rgba(139, 92, 246, 0.35));
}
.hero-title .w2 { background: linear-gradient(135deg, var(--mf-neon-cyan), var(--mf-neon-blue)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero-title .w3 { background: linear-gradient(135deg, var(--mf-neon-pink), #FFD2B0); -webkit-background-clip: text; background-clip: text; color: transparent; }

.hero-desc {
  font-size: 17px;
  color: rgba(255,255,255,0.75);
  margin: 0 0 28px;
  line-height: 1.7;
}
.hero-tags {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 36px;
}
.tag {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 8px 16px;
  border-radius: 999px;
  font-size: 13px; font-weight: 500;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.1);
  color: rgba(255,255,255,0.88);
  backdrop-filter: blur(12px);
  transition: all 0.3s ease;
  cursor: default;
}
.tag svg { width: 14px; height: 14px; color: inherit; flex-shrink: 0; }
.tag-veri { color: var(--mf-neon-cyan); border-color: rgba(103,232,249,0.3); background: rgba(103,232,249,0.08); }
.tag-ai   { color: var(--mf-neon-purple); border-color: rgba(139,92,246,0.35); background: rgba(139,92,246,0.08); }
.tag-lock { color: var(--mf-neon-blue); border-color: rgba(91,141,239,0.35); background: rgba(91,141,239,0.08); }
.tag:hover { transform: translateY(-2px); border-color: rgba(255,255,255,0.3); }

/* Hero 数据条 */
.hero-stats {
  display: flex; align-items: center; gap: 22px;
  padding: 18px 24px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 16px;
  backdrop-filter: blur(16px);
  width: fit-content;
}
.stat { display: flex; flex-direction: column; gap: 4px; min-width: 76px; }
.stat-num {
  font-size: 28px; font-weight: 800;
  color: #fff;
  line-height: 1;
}
.stat-num span {
  font-size: 16px;
  background: var(--mf-grad-brand);
  -webkit-background-clip: text; background-clip: text; color: transparent;
  margin-left: 2px;
}
.stat-label { font-size: 12px; color: rgba(255,255,255,0.55); letter-spacing: 0.5px; }
.stat-sep { width: 1px; height: 36px; background: rgba(255,255,255,0.12); }

/* Hero 右侧：头像行星系统 */
.hero-illu {
  position: relative;
  height: 460px;
  animation: hero-illu-in 1.1s cubic-bezier(0.2, 0.8, 0.2, 1) both;
  animation-delay: 0.15s;
}
@keyframes hero-illu-in {
  from { opacity: 0; transform: scale(0.9) translateY(20px); }
  to   { opacity: 1; transform: scale(1) translateY(0); }
}
.orbit {
  position: absolute;
  top: 50%; left: 50%;
  border-radius: 50%;
  border: 1px dashed rgba(167,139,250,0.25);
  transform: translate(-50%, -50%);
}
.orbit-1 { width: 200px; height: 200px; animation: orbit-spin 26s linear infinite; }
.orbit-2 { width: 310px; height: 310px; border-color: rgba(91,141,239,0.2); animation: orbit-spin 38s linear infinite reverse; border-style: dotted; }
.orbit-3 { width: 420px; height: 420px; border-color: rgba(240,141,165,0.15); animation: orbit-spin 52s linear infinite; }
@keyframes orbit-spin { to { transform: translate(-50%, -50%) rotate(360deg); } }

/* 卫星点 */
.sat {
  position: absolute;
  top: 50%; left: 50%;
  font-size: 14px;
  color: var(--mf-neon-cyan);
  text-shadow: 0 0 8px var(--mf-neon-cyan);
}
.sat-1 { color: var(--mf-neon-purple); text-shadow: 0 0 8px var(--mf-neon-purple); font-size: 16px; animation: sat-orbit-a 26s linear infinite; }
.sat-2 { color: var(--mf-neon-blue); font-size: 14px; animation: sat-orbit-b 38s linear infinite reverse; }
.sat-3 { color: var(--mf-neon-pink); text-shadow: 0 0 8px var(--mf-neon-pink); font-size: 18px; animation: sat-orbit-c 52s linear infinite; }
.sat-4 { color: var(--mf-neon-cyan); font-size: 20px; animation: sat-orbit-d 38s linear infinite reverse; }
.sat-5 { color: #fff; font-size: 16px; animation: sat-orbit-e 52s linear infinite; }

@keyframes sat-orbit-a { 0%{transform:translate(-50%,-50%) rotate(0) translateX(100px) rotate(0);} 100%{transform:translate(-50%,-50%) rotate(360deg) translateX(100px) rotate(-360deg);} }
@keyframes sat-orbit-b { 0%{transform:translate(-50%,-50%) rotate(60deg) translateX(155px) rotate(-60deg);} 100%{transform:translate(-50%,-50%) rotate(420deg) translateX(155px) rotate(-420deg);} }
@keyframes sat-orbit-c { 0%{transform:translate(-50%,-50%) rotate(130deg) translateX(210px) rotate(-130deg);} 100%{transform:translate(-50%,-50%) rotate(490deg) translateX(210px) rotate(-490deg);} }
@keyframes sat-orbit-d { 0%{transform:translate(-50%,-50%) rotate(220deg) translateX(155px) rotate(-220deg);} 100%{transform:translate(-50%,-50%) rotate(580deg) translateX(155px) rotate(-580deg);} }
@keyframes sat-orbit-e { 0%{transform:translate(-50%,-50%) rotate(310deg) translateX(210px) rotate(-310deg);} 100%{transform:translate(-50%,-50%) rotate(670deg) translateX(210px) rotate(-670deg);} }

/* 中央行星 */
.planet-wrap {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 180px; height: 180px;
  z-index: 5;
}
.planet-halo {
  position: absolute;
  inset: -24px;
  border-radius: 50%;
  background: radial-gradient(circle, var(--mf-neon-purple) 0%, transparent 65%);
  opacity: 0.35;
  filter: blur(8px);
  animation: halo-pulse 5s ease-in-out infinite;
  z-index: 0;
}
@keyframes halo-pulse {
  0%, 100% { opacity: 0.28; transform: scale(1); }
  50%      { opacity: 0.5;  transform: scale(1.08); }
}
.planet-ring {
  position: absolute;
  top: 50%; left: 50%;
  border-radius: 50%;
  transform: translate(-50%, -50%);
}
.planet-ring-1 {
  inset: -14px;
  background: conic-gradient(from 0deg, var(--mf-neon-blue), var(--mf-neon-purple), var(--mf-neon-pink), var(--mf-neon-blue));
  -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude;
  padding: 1px;
  opacity: 0.8;
  animation: ring-spin 8s linear infinite;
}
.planet-ring-2 {
  inset: -28px;
  border: 1px solid rgba(255,255,255,0.12);
  animation: ring-spin 16s linear infinite reverse;
}
@keyframes ring-spin { to { transform: translate(-50%, -50%) rotate(360deg); } }

.planet-core {
  position: relative;
  z-index: 2;
  width: 100%; height: 100%;
  border-radius: 50%;
  overflow: hidden;
  background: rgba(22, 26, 52, 0.75);
  box-shadow:
    0 0 0 4px rgba(255,255,255,0.1),
    0 20px 60px rgba(0,0,0,0.5),
    0 0 80px rgba(139,92,246,0.35);
  display: flex; align-items: center; justify-content: center;
}
.planet-img { width: 100%; height: 100%; object-fit: cover; display: block; }
.planet-fallback {
  width: 100%; height: 100%;
  display:flex; align-items: center; justify-content: center;
  font-size: 72px; font-weight: 800;
  color: #fff; letter-spacing: 1px;
  background: var(--mf-grad-brand);
}
/* 漂浮 chip */
.chip {
  position: absolute;
  display: inline-flex; align-items: center; gap: 6px;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.14);
  backdrop-filter: blur(12px);
  color: #fff;
  font-size: 13px; font-weight: 500;
  z-index: 6;
  box-shadow: 0 8px 24px rgba(0,0,0,0.25);
}
.chip-ic { font-size: 14px; }
.chip-user {
  top: 50%; left: 50%;
  margin: -145px 0 0 -145px;
  animation: chip-float-a 5s ease-in-out infinite;
  border-color: rgba(139,92,246,0.35);
}
.chip-ai {
  bottom: 50%; right: 50%;
  margin: 0 -145px -145px 0;
  animation: chip-float-b 6s ease-in-out infinite -2s;
  border-color: rgba(91,141,239,0.35);
}
@keyframes chip-float-a { 0%,100%{transform:translateY(0);} 50%{transform:translateY(-10px);} }
@keyframes chip-float-b { 0%,100%{transform:translateY(0);} 50%{transform:translateY(-12px);} }

/* Hero 底部波浪过渡 */
.hero-waves {
  position: absolute;
  bottom: -1px; left: 0; right: 0;
  height: 120px;
  pointer-events: none;
}
.hero-waves svg { width: 100%; height: 100%; display: block; }

/* ========== 3. 筛选条 - 轨道舱 ========== */
.filter-zone { margin-top: -48px; position: relative; z-index: 10; }
.filter-pod {
  position: relative;
  border-radius: 24px;
  padding: 1px;
  background: var(--mf-grad-border);
  box-shadow: 0 16px 48px rgba(0,0,0,0.35);
}
.pod-glow {
  position: absolute;
  inset: -1px;
  border-radius: 24px;
  background: var(--mf-grad-brand);
  opacity: 0.35;
  filter: blur(20px);
  z-index: -1;
}
.pod-inner {
  background: var(--mf-surface-glass);
  backdrop-filter: blur(24px) saturate(180%);
  -webkit-backdrop-filter: blur(24px) saturate(180%);
  border-radius: 23px;
  padding: 20px 24px 22px;
}
.pod-title {
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 14px; font-weight: 600;
  color: var(--mf-text-soft);
  margin-bottom: 16px;
}
.pod-ic { width: 16px; height: 16px; color: var(--mf-neon-blue); }
.filter-row {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr)) auto auto;
  gap: 12px;
  align-items: end;
}
.f-cell { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
.f-label {
  font-size: 12px; color: var(--mf-text-muted);
  padding-left: 2px; font-weight: 500;
}
.f-cell :deep(.el-select__wrapper),
.f-cell :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.65) !important;
  border-radius: 12px !important;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04) inset !important;
}
.btn-search, .btn-reset {
  height: 40px;
  padding: 0 22px;
  border-radius: 12px;
  font-size: 14px; font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
  display: inline-flex; align-items: center; gap: 6px;
  white-space: nowrap;
}
.btn-search {
  background: var(--mf-grad-brand);
  color: #fff;
  box-shadow: 0 6px 20px rgba(139,92,246,0.4);
}
.btn-search:hover { transform: translateY(-2px); box-shadow: 0 10px 28px rgba(139,92,246,0.55); }
.btn-search .b-ic { font-size: 15px; }
.btn-reset {
  background: rgba(255,255,255,0.55);
  color: var(--mf-text-main);
  border: 1px solid rgba(148,163,184,0.25);
}
.btn-reset:hover { background: rgba(139, 92, 246, 0.15); border-color: var(--mf-neon-purple); color: #c4b5fd; }

/* ========== 4. 推荐区 - Bento Grid ========== */
.rec-zone { margin-top: 44px; }
.rec-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 24px;
  margin-bottom: 24px;
}
.rec-head-left { display: flex; align-items: center; gap: 16px; }
.bar-mark {
  width: 5px; height: 42px;
  border-radius: 3px;
  background: var(--mf-grad-brand);
  box-shadow: 0 0 12px rgba(139,92,246,0.4);
}
.rec-title {
  font-size: 24px; font-weight: 800;
  color: #fff;
  margin: 0 0 6px;
  letter-spacing: -0.3px;
}
.rec-sub {
  font-size: 13px; color: rgba(255,255,255,0.55);
  margin: 0;
}
.rec-count {
  text-align: right;
  padding: 12px 18px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px;
  backdrop-filter: blur(8px);
}
.rc-num {
  font-size: 26px; font-weight: 800;
  background: var(--mf-grad-brand);
  -webkit-background-clip: text; background-clip: text; color: transparent;
  line-height: 1;
}
.rc-label { font-size: 11px; color: rgba(255,255,255,0.55); margin-top: 4px; letter-spacing: 0.5px; }

/* ========== 推荐卡片网格 ========== */
.bento-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 18px;
  min-height: 200px;
  padding: 20px 10px;
}

.bento-cell {
  position: relative;
  border-radius: 20px;
  display: flex;
  transition: transform 0.35s cubic-bezier(0.2, 0.8, 0.2, 1),
              box-shadow 0.35s ease;

  &:hover {
    transform: translateY(-6px);
    box-shadow: 0 20px 48px rgba(0, 0, 0, 0.45);
  }
}

.bento-cell .card-inner {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* 空状态 */
.empty-state {
  grid-column: 1 / -1;
  display: flex; flex-direction: column; align-items: center;
  padding: 80px 0;
  color: rgba(255,255,255,0.6);
}
.empty-planet {
  position: relative;
  width: 100px; height: 100px;
  margin-bottom: 24px;
  display: flex; align-items: center; justify-content: center;
}
.ep-ring {
  position: absolute;
  inset: -10px;
  border-radius: 50%;
  border: 1px dashed rgba(139,92,246,0.4);
  animation: ring-spin 10s linear infinite;
}
.ep-core {
  width: 80px; height: 80px;
  border-radius: 50%;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.1);
  display: flex; align-items: center; justify-content: center;
  font-size: 36px;
  backdrop-filter: blur(12px);
}
.empty-title { font-size: 17px; font-weight: 600; color: #fff; margin: 0 0 8px; }
.empty-desc { font-size: 13px; color: rgba(255,255,255,0.5); margin: 0; }

/* 加载更多 */
.load-more { text-align: center; margin-top: 36px; }
.btn-load {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 14px 32px;
  border-radius: 999px;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.15);
  color: #fff;
  font-size: 14px; font-weight: 600;
  cursor: pointer;
  backdrop-filter: blur(12px);
  transition: all 0.3s ease;
}
.btn-load:hover {
  background: var(--mf-grad-brand);
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(139,92,246,0.4);
}
.ld-ic { width: 16px; height: 16px; transition: transform 0.3s ease; }
.btn-load:hover .ld-ic { transform: translateX(3px); }

/* ========== 响应式 ========== */
@media (max-width: 1280px) {
  .hero-title { font-size: 48px; }
  .hero-inner { grid-template-columns: 1.15fr 1fr; gap: 36px; }
  .bento-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 1023px) {
  .hero { padding: 40px 0 0; min-height: auto; }
  .hero-inner {
    grid-template-columns: 1fr;
    gap: 28px;
    padding-bottom: 120px;
  }
  .hero-illu { order: -1; height: 340px; max-width: 400px; margin: 0 auto; width: 100%; }
  .hero-title { font-size: 38px; }
  .filter-row {
    grid-template-columns: repeat(3, 1fr);
  }
  .bento-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
  .rec-head { flex-direction: column; align-items: flex-start; }
  .rec-count { align-self: flex-end; }
}
@media (max-width: 767px) {
  .hero-title { font-size: 30px; }
  .hero-desc { font-size: 15px; }
  .hero-stats { flex-wrap: wrap; gap: 14px; padding: 14px 16px; width: 100%; box-sizing: border-box; }
  .stat-sep { display: none; }
  .hero-illu { height: 300px; }
  .planet-wrap { width: 150px; height: 150px; }
  .planet-fallback { font-size: 58px; }
  .orbit-1 { width: 170px; height: 170px; }
  .orbit-2 { width: 250px; height: 250px; }
  .orbit-3 { width: 320px; height: 320px; }
  .pod-inner { padding: 16px; }
  .filter-row { grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .btn-search, .btn-reset { grid-column: span 1; width: 100%; justify-content: center; }
  .rec-title { font-size: 20px; }
  .bento-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
  .wave-cell { transform: translateY(calc(var(--wave-y, 0px) * 0.4)) rotate(calc(var(--wave-rot, 0deg) * 0.3)); }
  .constellation-map { height: 400px; }
}
@media (max-width: 479px) {
  .hero-title { font-size: 26px; }
  .hero-tags { gap: 6px; }
  .tag { padding: 6px 12px; font-size: 12px; }
  .hero-stats { gap: 10px; }
  .stat { min-width: 60px; }
  .stat-num { font-size: 22px; }
  .filter-row { grid-template-columns: 1fr; }
  .bento-grid { grid-template-columns: 1fr; }
  .wave-cell { transform: none !important; }
  .wave-cell:hover { transform: translateY(-6px) scale(1.02) !important; }
  .chip-user { top: 50%; left: 50%; margin: -120px 0 0 -120px; }
  .chip-ai { bottom: 50%; right: 50%; margin: 0 -120px -120px 0; }
}
</style>

<style lang="scss">
/* =====================================================
   AI 灵魂匹配弹窗 - 全局样式（Teleport 脱离 scoped）
   ===================================================== */
body:has(.el-dialog.soul-match-dialog) {
  overflow: hidden !important;
}
.el-overlay:has(.el-dialog.soul-match-dialog) {
  overflow: hidden !important;
}

.el-dialog.soul-match-dialog {
  margin: 5vh auto 0 !important;
  top: auto !important;
  left: auto !important;
  right: auto !important;
  transform: none !important;
  width: min(680px, 94vw) !important;
  max-width: min(680px, 94vw) !important;
  max-height: 90vh !important;
  height: auto !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  overflow: hidden !important;
  box-sizing: border-box !important;
  border-radius: 24px !important;
  padding: 0 !important;
  background:
    radial-gradient(800px 500px at 10% -20%, rgba(139,92,246,0.15) 0%, transparent 60%),
    radial-gradient(600px 400px at 120% 10%, rgba(91,141,239,0.15) 0%, transparent 60%),
    linear-gradient(180deg, #10152A 0%, #141A33 100%);
  border: 1px solid rgba(139,92,246,0.25);
  box-shadow:
    0 32px 80px rgba(0,0,0,0.6),
    0 0 0 1px rgba(255,255,255,0.04) inset,
    0 0 60px rgba(139,92,246,0.15);
  color: #fff;
}
.el-dialog.soul-match-dialog .el-dialog__header {
  padding: 0 !important;
  margin: 0 !important;
  flex: 0 0 auto !important;
  min-height: 0 !important;
}
.el-dialog.soul-match-dialog .el-dialog__headerbtn { display: none !important; }

.el-dialog.soul-match-dialog .el-dialog__body {
  flex: 1 1 auto !important;
  min-height: 0 !important;
  max-height: calc(90vh - 72px) !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  padding: 0 24px 20px !important;
  margin: 0 !important;
  box-sizing: border-box;
  overscroll-behavior: contain;
  scrollbar-width: thin;
  scrollbar-color: rgba(139,92,246,0.45) transparent;
  scrollbar-gutter: stable;
}
.el-dialog.soul-match-dialog .el-dialog__body::-webkit-scrollbar { width: 7px; background: transparent; }
.el-dialog.soul-match-dialog .el-dialog__body::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #8b5cf6 0%, #5B8DEF 100%);
  border-radius: 4px; min-height: 40px;
}
.el-dialog.soul-match-dialog .el-dialog__body::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, #a78bfa 0%, #7FA6F5 100%);
}
.el-dialog.soul-match-dialog .el-dialog__body::-webkit-scrollbar-track { background: transparent; }

/* Header */
.sm-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 20px 24px;
  background:
    linear-gradient(135deg, rgba(139,92,246,0.14) 0%, rgba(91,141,239,0.12) 100%);
  border-bottom: 1px solid rgba(255,255,255,0.08);
  box-sizing: border-box;
}
.sm-header-text { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.sm-title {
  font-size: 18px; font-weight: 700; color: #fff;
  display: flex; align-items: center; gap: 10px;
}
.sm-spark {
  color: #67e8f9;
  filter: drop-shadow(0 0 6px currentColor);
  animation: twinkle 1.6s ease-in-out infinite;
}
@keyframes twinkle { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.3); opacity: 0.75; } }
.sm-sub { font-size: 13px; color: rgba(255,255,255,0.55); margin: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sm-sub b { color: #67e8f9; font-weight: 600; }
.sm-close {
  width: 34px; height: 34px; border: none; border-radius: 50%;
  background: rgba(255,255,255,0.08);
  color: rgba(255,255,255,0.75);
  display: flex; align-items: center; justify-content: center;
  cursor: pointer;
  transition: all 0.2s; flex-shrink: 0;
  border: 1px solid rgba(255,255,255,0.1);
}
.sm-close svg { width: 16px; height: 16px; }
.sm-close:hover { background: linear-gradient(135deg, #8b5cf6, #5B8DEF); color: #fff; border-color: transparent; }

/* Body */
.sm-body { padding-top: 16px; padding-bottom: 4px; box-sizing: border-box; min-height: 0; }

/* Loading */
.sm-loading-wrap {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 48px 0;
  gap: 16px;
}
.sm-ring-skeleton {
  width: 150px; height: 150px; border-radius: 50%;
  background: conic-gradient(from 0deg, #5B8DEF, #a78bfa, #F08DA5, #5B8DEF);
  filter: blur(2px);
  animation: sm-spin 2s linear infinite;
  -webkit-mask: radial-gradient(circle, transparent 60%, #000 61%);
          mask: radial-gradient(circle, transparent 60%, #000 61%);
  opacity: 0.6; flex-shrink: 0;
}
.sm-loading-tip { font-size: 15px; color: #fff; font-weight: 500; margin: 0; }
.sm-loading-sub { font-size: 13px; color: rgba(255,255,255,0.5); margin: 0; }
@keyframes sm-spin { to { transform: rotate(360deg); } }

/* 分数环 + 等级卡 */
.sm-top {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 18px;
  align-items: center;
  margin-bottom: 14px;
  min-height: 0;
}
.score-ring-wrap {
  position: relative;
  width: 200px; max-width: 100%;
  aspect-ratio: 1 / 1;
  margin: 0 auto;
  flex-shrink: 0;
  box-sizing: border-box;
}
.score-ring-wrap .score-ring { width: 100%; height: 100%; display: block; filter: drop-shadow(0 0 12px rgba(139,92,246,0.3)); }
.score-inner {
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.score-num {
  font-size: 54px; font-weight: 800; line-height: 1;
  background: linear-gradient(135deg, #a78bfa 0%, #F08DA5 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
  letter-spacing: -1px;
}
.score-suffix { font-size: 12px; color: rgba(255,255,255,0.55); margin-top: 6px; letter-spacing: 1px; }

.level-card {
  --bar: #8b5cf6;
  position: relative;
  padding: 16px 18px;
  border-radius: 16px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-left: 4px solid var(--bar);
  display: flex; flex-direction: column; gap: 10px;
  min-height: 0;
  min-width: 0;
  box-sizing: border-box;
  backdrop-filter: blur(12px);
}
.level-top { display: flex; align-items: center; gap: 10px; }
.level-emoji { font-size: 30px; line-height: 1; }
.level-name {
  font-size: 20px; font-weight: 700;
  background: linear-gradient(135deg, #a78bfa 0%, #F08DA5 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
  display: inline-block; width: fit-content;
}
.level-summary { font-size: 13px; color: rgba(255,255,255,0.7); line-height: 1.7; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.level-card .refresh-btn {
  align-self: flex-start;
  display: inline-flex; align-items: center; gap: 6px;
  padding: 6px 14px; font-size: 12px;
  color: #67e8f9;
  background: rgba(103,232,249,0.08);
  border: 1px solid rgba(103,232,249,0.25);
  border-radius: 999px; cursor: pointer; font-weight: 500;
  transition: all 0.25s;
}
.level-card .refresh-btn .el-icon { font-size: 12px; }
.level-card .refresh-btn:hover { background: rgba(103,232,249,0.18); transform: translateY(-1px); }

/* 通用卡片 */
.dims-card, .col-card, .ice-card {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 14px;
  padding: 14px 16px;
  margin-bottom: 10px;
  box-sizing: border-box;
  min-height: 0;
  min-width: 0;
  backdrop-filter: blur(8px);
}
.card-title {
  font-size: 13px; font-weight: 600; color: #fff;
  margin-bottom: 10px;
  letter-spacing: 0.3px;
}

/* 维度条 */
.dim-list { display: flex; flex-direction: column; gap: 12px; }
.dim-item { display: flex; flex-direction: column; gap: 6px; }
.dim-head { display: flex; justify-content: space-between; align-items: center; }
.dim-head .dim-name { font-size: 13px; color: rgba(255,255,255,0.75); font-weight: 500; }
.dim-head .dim-score { font-size: 13px; font-weight: 700; }
.dim-bar { height: 7px; background: rgba(255,255,255,0.06); border-radius: 999px; overflow: hidden; }
.dim-bar .dim-fill { height: 100%; border-radius: 999px; transition: width 1s cubic-bezier(0.4, 0, 0.2, 1); box-shadow: 0 0 10px rgba(139,92,246,0.3); }
.dim-reason { font-size: 12px; color: rgba(255,255,255,0.45); line-height: 1.5; }

/* 两列 */
.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 10px;
  min-height: 0;
}
.col-card { margin-bottom: 0; }
.col-card ul { margin: 0; padding-left: 18px; }
.col-card ul li { font-size: 12.5px; color: rgba(255,255,255,0.72); line-height: 1.7; }
.col-card ul li::marker { color: #F08DA5; font-size: 12px; }
.col-card .empty-p { font-size: 12.5px; color: rgba(255,255,255,0.45); margin: 0; }
.risks-card ul li::marker { color: #F59E0B; }

/* 破冰 */
.ice-card .ice-list { display: flex; flex-direction: column; gap: 9px; margin-bottom: 12px; }
.ice-item {
  display: flex; align-items: center; gap: 10px;
  padding: 11px 14px;
  background: linear-gradient(135deg, rgba(139,92,246,0.1) 0%, rgba(91,141,239,0.08) 100%);
  border: 1px solid rgba(139,92,246,0.2);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.25s;
  min-width: 0;
}
.ice-item:hover {
  background: linear-gradient(135deg, rgba(139,92,246,0.18) 0%, rgba(91,141,239,0.16) 100%);
  border-color: rgba(139,92,246,0.45);
  transform: translateX(3px);
}
.ice-item .ice-idx {
  width: 24px; height: 24px; border-radius: 50%; flex-shrink: 0;
  background: linear-gradient(135deg, #8b5cf6, #F08DA5);
  color: #fff; font-size: 11px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
}
.ice-item .ice-text { flex: 1; font-size: 13px; color: rgba(255,255,255,0.88); line-height: 1.6; min-width: 0; word-break: break-word; }
.ice-item .ice-cp {
  font-size: 11px; color: #67e8f9; font-weight: 500; padding: 3px 10px;
  background: rgba(255,255,255,0.06); border-radius: 999px;
  border: 1px solid rgba(103,232,249,0.2);
  flex-shrink: 0;
}
.suggest-topic {
  display: flex; align-items: flex-start; gap: 10px;
  padding: 10px 14px;
  background: linear-gradient(90deg, rgba(245,158,11,0.08) 0%, rgba(240,141,165,0.08) 100%);
  border: 1px solid rgba(245,158,11,0.15);
  border-radius: 10px;
}
.suggest-topic .topic-label {
  font-size: 11px; font-weight: 600; color: #F59E0B; white-space: nowrap; flex-shrink: 0; padding-top: 1px;
}
.suggest-topic .topic-text { font-size: 12.5px; color: rgba(255,255,255,0.72); line-height: 1.55; word-break: break-word; }
.cache-tip {
  font-size: 12px; color: rgba(255,255,255,0.4); text-align: center;
  padding: 6px 0 0;
}

/* 响应式 */
@media (max-width: 767px) {
  .el-dialog.soul-match-dialog { margin: 4vh auto 0 !important; max-height: 92vh !important; }
  .el-dialog.soul-match-dialog .el-dialog__body { padding: 0 14px 14px !important; max-height: calc(92vh - 62px) !important; }
  .sm-header { padding: 14px 16px; }
  .sm-title { font-size: 16px; }
  .sm-sub { font-size: 12px; }
  .sm-body { padding-top: 12px; }
  .sm-top { grid-template-columns: 1fr; gap: 12px; margin-bottom: 10px; }
  .score-ring-wrap { width: 160px; }
  .score-num { font-size: 42px; }
  .level-card { padding: 12px 14px; gap: 8px; }
  .level-emoji { font-size: 26px; }
  .level-name { font-size: 17px; }
  .two-col { grid-template-columns: 1fr; gap: 10px; margin-bottom: 10px; }
  .dims-card, .col-card, .ice-card { padding: 11px 12px; margin-bottom: 8px; }
  .dim-list { gap: 10px; }
}
@media (max-width: 479px) {
  .score-ring-wrap { width: 140px; }
  .score-num { font-size: 36px; }
  .sm-title { font-size: 15px; gap: 6px; }
}
</style>
