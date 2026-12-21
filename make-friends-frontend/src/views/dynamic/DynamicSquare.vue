<template>
  <div class="dynamic-square">
    <div class="square-container">
      <div class="square-head">
        <h1 class="page-title"><span class="bar"></span>动态广场</h1>
        <p class="page-sub">看看大家在分享什么有趣的事 ✨</p>
      </div>

      <!-- 推荐排序切换 -->
      <div class="sort-bar mf-card">
        <button
          v-for="s in sorts"
          :key="s.key"
          class="sort-btn"
          :class="{ active: sort === s.key }"
          @click="changeSort(s.key)"
        >
          <el-icon><component :is="s.icon" /></el-icon>
          {{ s.label }}
        </button>
      </div>

      <!-- 空状态：无数据时直接显示紧凑卡片 -->
      <div v-if="!loading && list.length === 0" class="empty-state">
        <div class="empty-emoji">📭</div>
        <p>广场还很安静，来发布第一条动态吧~</p>
      </div>

      <!-- 瀑布流动态列表：两列独立堆叠，图文混排紧密贴合不留白 -->
      <div v-else class="dynamic-list">
        <div class="dynamic-column" v-for="(col, ci) in columns" :key="ci">
          <DynamicCard
            v-for="d in col"
            :key="d.id"
            :data="d"
            @deleted="onDeleted"
          />
        </div>
      </div>

      <!-- 触底加载哨兵 -->
      <div ref="loadMoreRef" class="load-sentinel">
        <div v-if="loading" class="loading-tip">加载中...</div>
        <button v-else-if="hasMore && list.length" class="load-more-btn" @click="loadMore">
          加载更多
        </button>
        <div v-else-if="!hasMore && list.length" class="loading-tip">— 已经到底啦 —</div>
      </div>
    </div>

    <!-- 悬浮发布按钮 -->
    <button class="fab" @click="$router.push('/dynamic/publish')">
      <el-icon><Plus /></el-icon>
      <span>发布</span>
    </button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { Plus, Star, Clock } from '@element-plus/icons-vue'
import DynamicCard from '@/components/DynamicCard.vue'
import { getDynamicList } from '@/api/dynamic'

const loading = ref(false)
const list = ref([])
const sort = ref('new')
const page = ref(1)
const pageSize = 10
const hasMore = ref(true)
const loadMoreRef = ref(null)
let observer = null

// 按视口宽度决定列数：宽屏 2 列瀑布流，窄屏 1 列。
// 动态按顺序轮流分配到各列，各列独立堆叠，避免 Grid 同行等高导致矮卡片下方留白，
// 同时保持整体的时间先后顺序。
const columnCount = ref(window.innerWidth >= 768 ? 2 : 1)
function onResize() {
  const next = window.innerWidth >= 768 ? 2 : 1
  if (next !== columnCount.value) columnCount.value = next
}
const columns = computed(() => {
  const cols = Array.from({ length: columnCount.value }, () => [])
  list.value.forEach((d, i) => {
    cols[i % columnCount.value].push(d)
  })
  return cols
})

const sorts = [
  { key: 'new', label: '最新', icon: Clock },
  { key: 'hot', label: '热门', icon: Star }
]

async function loadData(reset = false) {
  if (loading.value) return
  if (reset) {
    page.value = 1
    hasMore.value = true
  }
  if (!hasMore.value) return
  loading.value = true
  try {
    const res = await getDynamicList({ page: page.value, pageSize, sort: sort.value })
    const data = res.data || res
    const records = data.records || data || []
    if (reset) {
      list.value = records
    } else {
      list.value = list.value.concat(records)
    }
    const total = data.total || records.length
    hasMore.value = list.value.length < total && records.length > 0
    if (records.length > 0) page.value++
  } catch (e) {
    if (reset) list.value = mockList()
  } finally {
    loading.value = false
  }
}

function loadMore() {
  if (hasMore.value && !loading.value) loadData()
}

function changeSort(key) {
  if (sort.value === key) return
  sort.value = key
  loadData(true)
}

function onDeleted(id) {
  list.value = list.value.filter((d) => d.id !== id)
}

function mockList() {
  const names = ['林夕', '苏沐', '夏安', '顾川']
  return names.map((n, i) => ({
    id: 2000 + i,
    userId: 1000 + i,
    nickname: n,
    avatar: '',
    content: '今天天气真好，去公园散步啦~ 阳光温暖，心情也跟着明朗起来。生活就是要发现这些小确幸呀 ☀️',
    images: [],
    likeCount: Math.floor(Math.random() * 50),
    commentCount: Math.floor(Math.random() * 10),
    liked: false,
    createdAt: new Date(Date.now() - i * 3600000).toISOString()
  }))
}

function setupObserver() {
  if (!loadMoreRef.value) return
  if (observer) observer.disconnect()
  observer = new IntersectionObserver(
    (entries) => {
      if (entries[0]?.isIntersecting && hasMore.value && !loading.value) {
        loadMore()
      }
    },
    { rootMargin: '240px 0px' }
  )
  observer.observe(loadMoreRef.value)
}

onMounted(() => {
  window.addEventListener('resize', onResize)
  loadData(true).then(() => nextTick(setupObserver))
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  if (observer) {
    observer.disconnect()
    observer = null
  }
})
</script>

<style lang="scss" scoped>
.dynamic-square {
  padding: 30px 0 80px;
  position: relative;
}

/* 动态广场专属宽容器：充分利用屏幕，左右留白 */
.square-container {
  max-width: 1240px;
  margin: 0 auto;
  padding: 0 32px;
  width: 100%;
}

.square-head {
  margin-bottom: 20px;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 26px;
  font-weight: 800;
  color: #1F2A44;
  margin: 0 0 6px;

  .bar {
    width: 6px;
    height: 26px;
    border-radius: 3px;
    background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
  }
}

.page-sub {
  margin: 0;
  font-size: 14px;
  color: #5B6580;
  padding-left: 16px;
}

.sort-bar {
  display: flex;
  gap: 8px;
  padding: 8px;
  margin-bottom: 22px;

  .sort-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 8px 20px;
    border: none;
    border-radius: 999px;
    background: transparent;
    color: #5B6580;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.25s ease;

    &:hover {
      background: rgba(76,111,255,0.08);
      color: #F26084;
    }

    &.active {
      background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
      color: #fff;
      box-shadow: 0 4px 12px rgba(255, 107, 157, 0.3);
    }
  }
}

/* 瀑布流：两列各自独立堆叠，卡片紧密贴合，图文混排不留白 */
.dynamic-list {
  display: flex;
  align-items: flex-start;
  gap: 18px;
}

.dynamic-column {
  flex: 1 1 0;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

:deep(.dynamic-card) {
  margin-bottom: 0 !important;
}

.load-sentinel {
  display: flex;
  justify-content: center;
  padding: 26px 0 8px;
  min-height: 56px;
}

.load-more-btn {
  padding: 10px 32px;
  border: 1px solid #DDE5FB;
  border-radius: 999px;
  background: #fff;
  color: #4C6FFF;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.25s ease;
  &:hover {
    background: #F4F7FF;
    border-color: #4C6FFF;
  }
}

.loading-tip {
  text-align: center;
  padding: 12px 20px;
  color: #8B94AA;
  font-size: 13px;
}

.empty-state {
  text-align: center;
  padding: 46px 24px;
  margin: 18px auto;
  max-width: 460px;
  color: #8B94AA;
  background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFF 100%);
  border: 1px solid #EDF0F8;
  border-radius: 20px;
  box-shadow: 0 10px 34px -18px rgba(76, 111, 255, 0.28);

  .empty-emoji {
    font-size: 48px;
    margin-bottom: 12px;
  }

  p {
    margin: 0;
    font-size: 14px;
  }
}

.fab {
  position: fixed;
  right: 40px;
  bottom: 40px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 14px 26px;
  border: none;
  border-radius: 999px;
  background: linear-gradient(135deg, #FF7A9A 0%, #7C6EF0 100%);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 10px 26px rgba(255, 107, 157, 0.45);
  transition: all 0.3s ease;
  z-index: 50;

  .el-icon {
    font-size: 18px;
  }

  &:hover {
    transform: translateY(-3px) scale(1.04);
    box-shadow: 0 14px 32px rgba(168, 85, 247, 0.5);
  }
}

/* ================== DynamicSquare 响应式 ================== */
@media (max-width: 1023px) {
  .dynamic-square { padding: 20px 0 30px; }
  .square-container { padding: 0 24px; }
  .page-title { font-size: 22px; }
  .fab { right: 24px; bottom: 24px; padding: 12px 20px; }
}
@media (max-width: 767px) {
  .dynamic-square { padding: 14px 0 24px; }
  .square-container { padding: 0 14px; }
  .page-title { font-size: 19px; gap: 8px; .bar { height: 18px; width: 4px; } }
  .page-sub { font-size: 13px; padding-left: 12px; }
  .dynamic-list { gap: 14px; }
  .dynamic-column { gap: 14px; }
  .fab {
    right: 14px; bottom: 14px;
    padding: 10px 16px; font-size: 13.5px;
    .el-icon { font-size: 16px; }
  }
  .empty-state { padding: 40px 16px; .empty-emoji { font-size: 40px; } }
}
@media (max-width: 479px) {
  .page-title { font-size: 17px; }
  .page-sub { font-size: 12px; padding-left: 9px; }
  .fab {
    right: 12px; bottom: calc(12px + env(safe-area-inset-bottom));
    span:not(.el-icon) { display: none; }
    padding: 12px;
  }
}
</style>
