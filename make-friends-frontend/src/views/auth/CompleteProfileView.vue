<template>
  <div class="complete-profile-page">
    <!-- 装饰浮动圆 -->
    <div class="blob blob-1"></div>
    <div class="blob blob-2"></div>
    <div class="blob blob-3"></div>
    <div class="blob blob-4"></div>

    <div class="cp-card">
      <div class="cp-brand">
        <div class="cp-logo">✨</div>
        <h1 class="cp-title gradient-text">完善个人资料</h1>
        <p class="cp-sub">填写真实信息，帮你更快找到志同道合的Meeture 💕</p>
        <div class="cp-step">
          <span class="step-dot done"></span>
          <span class="step-line done"></span>
          <span class="step-dot active"></span>
          <span class="step-line"></span>
          <span class="step-dot"></span>
          <div class="step-labels">
            <span>注册账号</span>
            <span>完善资料</span>
            <span>开启Meeture</span>
          </div>
        </div>
      </div>

      <el-form ref="formRef" :model="form" label-width="90px" size="large" class="cp-form">
        <el-form-item label="生日">
          <el-date-picker
            v-model="form.birthday"
            type="date"
            placeholder="选择你的生日"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
          <div class="age-display" v-if="autoAge !== null">
            🎂 年龄：<b>{{ autoAge }}</b> 岁<span class="age-tip">（根据生日自动计算）</span>
          </div>
          <div class="age-display age-empty" v-else>
            👶 选择生日后将自动计算年龄
          </div>
        </el-form-item>

        <el-form-item label="身高(cm)">
          <el-input-number v-model="form.height" :min="140" :max="220" controls-position="right" style="width: 100%" />
        </el-form-item>

        <el-form-item label="体重(kg)">
          <el-input-number v-model="form.weight" :min="35" :max="150" controls-position="right" style="width: 100%" />
        </el-form-item>

        <el-form-item label="城市">
          <el-input v-model="form.city" placeholder="你所在的城市，如：北京" :prefix-icon="Location" />
        </el-form-item>

        <!-- 职业弹窗选择 -->
        <el-form-item label="职业">
          <div class="picker-field">
            <div class="picker-selected" v-if="occupationList.length">
              <span class="selected-tag" v-for="(o, i) in occupationList" :key="'occ-'+i">
                {{ o }}
                <el-icon class="remove" @click="removeOccupation(i)"><Close /></el-icon>
              </span>
              <span class="picker-count">已选 {{ occupationList.length }}/2</span>
            </div>
            <div class="picker-empty" v-else-if="!dictLoading">暂未选择职业（可跳过）</div>
            <div class="picker-empty" v-else><span class="loader-inline"></span> 加载中...</div>
            <el-button class="picker-btn" type="primary" plain @click="openOccupationDialog">
              <el-icon><Briefcase /></el-icon>选择职业
            </el-button>
          </div>
        </el-form-item>

        <!-- 兴趣爱好弹窗选择 -->
        <el-form-item label="兴趣爱好">
          <div class="picker-field">
            <div class="picker-selected hobby-selected" v-if="hobbyList.length">
              <span class="selected-tag hobby-tag-pretty" v-for="(h, i) in hobbyList" :key="'hb-'+i">
                {{ h }}
                <el-icon class="remove" @click="removeHobby(i)"><Close /></el-icon>
              </span>
              <span class="picker-count" :class="{ full: hobbyList.length >= 10 }">已选 {{ hobbyList.length }}/10</span>
            </div>
            <div class="picker-empty" v-else-if="!dictLoading">暂未选择兴趣爱好（可跳过）</div>
            <div class="picker-empty" v-else><span class="loader-inline"></span> 加载中...</div>
            <el-button class="picker-btn hobby-btn" type="primary" plain @click="openHobbyDialog">
              <el-icon><Star /></el-icon>选择爱好
            </el-button>
          </div>
        </el-form-item>

        <div class="cp-actions">
          <button type="button" class="skip-btn" @click="onSkip">暂不设置，跳过</button>
          <button type="button" class="save-btn" :class="{ loading }" @click="onSave" :disabled="loading">
            <span v-if="!loading">完成设置 →</span>
            <span v-else class="loader"></span>
          </button>
        </div>
        <p class="cp-tip">💡 以上信息均为选填，可随时在「我的 → 编辑资料」中补充或修改</p>
      </el-form>
    </div>

    <p class="copyright">© 2026 Meeture · Meet your future</p>

    <!-- 职业选择弹窗 -->
    <Teleport to="body">
      <el-dialog
        v-model="occupationDialogVisible"
        title="选择职业"
        width="680px"
        :close-on-click-modal="false"
        destroy-on-close
        align-center
        class="dict-dialog"
      >
        <div class="dialog-search">
          <el-input v-model="occupationSearch" placeholder="搜索职业，如：设计师" :prefix-icon="Search" clearable />
        </div>
        <div class="dialog-selected-bar">
          <span class="bar-label">已选 <b>{{ tempOccupationList.length }}</b>/2</span>
          <div class="bar-tags" v-if="tempOccupationList.length">
            <span class="selected-tag" v-for="(o, i) in tempOccupationList" :key="'temp-occ-'+i">
              {{ o }}<el-icon class="remove" @click="tempOccupationList.splice(i, 1)"><Close /></el-icon>
            </span>
          </div>
          <span class="bar-hint" v-else>点击下方选项进行选择，最多 2 个（可跳过）</span>
        </div>
        <div class="dialog-scroll">
          <div class="dict-grid" v-if="!occupationSearch && occupationDictByCat.length">
            <div class="dict-cat" v-for="cat in occupationDictByCat" :key="'oc-'+cat.name">
              <div class="dict-cat-title">{{ cat.name }}</div>
              <div class="dict-chips">
                <div
                  class="dict-chip"
                  :class="{
                    active: tempOccupationList.includes(item.name),
                    disabled: !tempOccupationList.includes(item.name) && tempOccupationList.length >= 2
                  }"
                  v-for="item in cat.items"
                  :key="'o-'+item.id"
                  @click="toggleTempOccupation(item)"
                >
                  <span class="chip-icon" v-if="item.icon">{{ item.icon }}</span>
                  <span class="chip-name">{{ item.name }}</span>
                </div>
              </div>
            </div>
          </div>
          <div class="dict-grid" v-else-if="occupationSearch">
            <div class="dict-chips search-results">
              <div
                class="dict-chip"
                :class="{
                  active: tempOccupationList.includes(item.name),
                  disabled: !tempOccupationList.includes(item.name) && tempOccupationList.length >= 2
                }"
                v-for="item in filteredOccupations"
                :key="'o-search-'+item.id"
                @click="toggleTempOccupation(item)"
              >
                <span class="chip-icon" v-if="item.icon">{{ item.icon }}</span>
                <span class="chip-name">{{ item.name }}</span>
                <span class="chip-cat-tag">{{ item.category }}</span>
              </div>
            </div>
            <div class="no-result" v-if="filteredOccupations.length === 0">未找到相关职业</div>
          </div>
        </div>
        <template #footer>
          <div class="dialog-footer">
            <el-button @click="clearTempOccupation">清空</el-button>
            <div class="footer-right">
              <el-button @click="occupationDialogVisible = false">取消</el-button>
              <el-button type="primary" @click="confirmOccupation">确定</el-button>
            </div>
          </div>
        </template>
      </el-dialog>
    </Teleport>

    <!-- 兴趣爱好选择弹窗 -->
    <Teleport to="body">
      <el-dialog
        v-model="hobbyDialogVisible"
        title="选择兴趣爱好"
        width="720px"
        :close-on-click-modal="false"
        destroy-on-close
        align-center
        class="dict-dialog hobby-dialog"
      >
        <div class="dialog-search">
          <el-input v-model="hobbySearch" placeholder="搜索爱好，如：摄影、旅行" :prefix-icon="Search" clearable />
        </div>
        <div class="dialog-selected-bar">
          <span class="bar-label">已选 <b :class="{ full: tempHobbyList.length >= 10 }">{{ tempHobbyList.length }}</b>/10</span>
          <div class="bar-tags" v-if="tempHobbyList.length">
            <span class="selected-tag hobby-tag-pretty" v-for="(h, i) in tempHobbyList" :key="'temp-hob-'+i">
              {{ h }}<el-icon class="remove" @click="tempHobbyList.splice(i, 1)"><Close /></el-icon>
            </span>
          </div>
          <span class="bar-hint" v-else>点击下方选项进行选择，最多 10 个（可跳过）</span>
        </div>
        <div class="dialog-scroll">
          <div class="dict-grid" v-if="!hobbySearch && hobbyDictByCat.length">
            <div class="dict-cat" v-for="cat in hobbyDictByCat" :key="'hc-'+cat.name">
              <div class="dict-cat-title">{{ cat.name }}</div>
              <div class="dict-chips">
                <div
                  class="dict-chip hobby-chip"
                  :class="{
                    active: tempHobbyList.includes(item.name),
                    disabled: !tempHobbyList.includes(item.name) && tempHobbyList.length >= 10
                  }"
                  v-for="item in cat.items"
                  :key="'h-'+item.id"
                  @click="toggleTempHobby(item)"
                >
                  <span class="chip-icon" v-if="item.icon">{{ item.icon }}</span>
                  <span class="chip-name">{{ item.name }}</span>
                </div>
              </div>
            </div>
          </div>
          <div class="dict-grid" v-else-if="hobbySearch">
            <div class="dict-chips search-results">
              <div
                class="dict-chip hobby-chip"
                :class="{
                  active: tempHobbyList.includes(item.name),
                  disabled: !tempHobbyList.includes(item.name) && tempHobbyList.length >= 10
                }"
                v-for="item in filteredHobbies"
                :key="'h-search-'+item.id"
                @click="toggleTempHobby(item)"
              >
                <span class="chip-icon" v-if="item.icon">{{ item.icon }}</span>
                <span class="chip-name">{{ item.name }}</span>
                <span class="chip-cat-tag">{{ item.category }}</span>
              </div>
            </div>
            <div class="no-result" v-if="filteredHobbies.length === 0">未找到相关爱好</div>
          </div>
        </div>
        <template #footer>
          <div class="dialog-footer">
            <el-button @click="clearTempHobby">清空</el-button>
            <div class="footer-right">
              <el-button @click="hobbyDialogVisible = false">取消</el-button>
              <el-button type="primary" @click="confirmHobby">确定</el-button>
            </div>
          </div>
        </template>
      </el-dialog>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Location, Briefcase, Close, Star, Search } from '@element-plus/icons-vue'
import { updateUser } from '@/api/user'
import { login } from '@/api/auth'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const dictLoading = ref(true)

const hobbyList = ref([])
const occupationList = ref([])
const hobbyDict = ref([])
const occupationDict = ref([])

const occupationDialogVisible = ref(false)
const hobbyDialogVisible = ref(false)
const occupationSearch = ref('')
const hobbySearch = ref('')
const tempOccupationList = ref([])
const tempHobbyList = ref([])

const form = reactive({
  birthday: '',
  height: 170,
  weight: 55,
  city: '',
  occupation: '',
  hobbies: ''
})

/* 根据生日（YYYY-MM-DD / Date）计算周岁，注意今年生日还没到要减一岁 */
function calcAge(birthday) {
  if (!birthday) return null
  const b = (birthday instanceof Date) ? birthday : new Date(String(birthday).replace(/-/g, '/'))
  if (isNaN(b.getTime())) return null
  const t = new Date()
  let age = t.getFullYear() - b.getFullYear()
  const m = t.getMonth() - b.getMonth()
  if (m < 0 || (m === 0 && t.getDate() < b.getDate())) age--
  if (age < 0) return 0
  if (age > 150) return null
  return age
}

/* 年龄：跟随生日变化，纯计算值，不允许用户手动改，避免和生日矛盾 */
const autoAge = computed(() => calcAge(form.birthday))

const occupationDictByCat = computed(() => {
  const map = new Map()
  for (const item of occupationDict.value || []) {
    const key = item.category || '其他'
    if (!map.has(key)) map.set(key, [])
    map.get(key).push(item)
  }
  const result = []
  map.forEach((items, name) => result.push({ name, items }))
  return result
})

const hobbyDictByCat = computed(() => {
  const map = new Map()
  for (const item of hobbyDict.value || []) {
    const key = item.category || '其他'
    if (!map.has(key)) map.set(key, [])
    map.get(key).push(item)
  }
  const result = []
  map.forEach((items, name) => result.push({ name, items }))
  return result
})

const filteredOccupations = computed(() => {
  if (!occupationSearch.value) return []
  const kw = occupationSearch.value.trim().toLowerCase()
  return (occupationDict.value || []).filter(item =>
    item.name.toLowerCase().includes(kw) ||
    (item.category && item.category.toLowerCase().includes(kw))
  )
})

const filteredHobbies = computed(() => {
  if (!hobbySearch.value) return []
  const kw = hobbySearch.value.trim().toLowerCase()
  return (hobbyDict.value || []).filter(item =>
    item.name.toLowerCase().includes(kw) ||
    (item.category && item.category.toLowerCase().includes(kw))
  )
})

/* -------- 职业操作 -------- */
function openOccupationDialog() {
  tempOccupationList.value = [...occupationList.value]
  occupationSearch.value = ''
  occupationDialogVisible.value = true
}
function toggleTempOccupation(item) {
  const name = item.name
  const idx = tempOccupationList.value.indexOf(name)
  if (idx >= 0) { tempOccupationList.value.splice(idx, 1); return }
  if (tempOccupationList.value.length >= 2) { ElMessage.warning('最多选择 2 个职业'); return }
  tempOccupationList.value.push(name)
}
function clearTempOccupation() { tempOccupationList.value = [] }
function confirmOccupation() {
  occupationList.value = [...tempOccupationList.value]
  occupationDialogVisible.value = false
}
function removeOccupation(i) { occupationList.value.splice(i, 1) }

/* -------- 兴趣爱好操作 -------- */
function openHobbyDialog() {
  tempHobbyList.value = [...hobbyList.value]
  hobbySearch.value = ''
  hobbyDialogVisible.value = true
}
function toggleTempHobby(item) {
  const name = item.name
  const idx = tempHobbyList.value.indexOf(name)
  if (idx >= 0) { tempHobbyList.value.splice(idx, 1); return }
  if (tempHobbyList.value.length >= 10) { ElMessage.warning('最多选择 10 个兴趣爱好'); return }
  tempHobbyList.value.push(name)
}
function clearTempHobby() { tempHobbyList.value = [] }
function confirmHobby() {
  hobbyList.value = [...tempHobbyList.value]
  hobbyDialogVisible.value = false
}
function removeHobby(i) { hobbyList.value.splice(i, 1) }

/* -------- 跳过 -------- */
function onSkip() {
  ElMessage.info('已跳过资料设置，可稍后在「我的 → 编辑资料」中完善')
  router.replace('/login')
}

/* -------- 保存资料 -------- */
async function ensureLogin() {
  // 如果已经登录直接返回 true
  if (userStore.isLogin) return true
  // 否则尝试用注册时的 query 中的 phone + password 静默登录
  const phone = route.query.phone
  const password = route.query.password
  if (!phone || !password) {
    // 拿不到就直接跳登录页
    return false
  }
  try {
    const res = await login({ phone: String(phone), password: String(password) })
    const token = (res && res.data && res.data.token) || (res && res.token)
    if (token) {
      userStore.setToken(token)
      await userStore.fetchUserInfo()
      return true
    }
    return false
  } catch (e) {
    return false
  }
}

async function onSave() {
  loading.value = true
  try {
    const hasAny = form.birthday || autoAge.value !== null || form.height !== 170 ||
                    form.weight !== 55 || form.city ||
                    occupationList.value.length || hobbyList.value.length
    if (!hasAny) {
      // 用户什么都没填也点了完成 → 等同跳过
      ElMessage.info('暂未填写资料，已跳转登录')
      router.replace('/login')
      return
    }

    // 尝试拿到登录态
    const loggedIn = await ensureLogin()
    if (loggedIn) {
      try {
        const data = {
          birthday: form.birthday || undefined,
          age: (autoAge.value !== null && autoAge.value !== undefined) ? autoAge.value : undefined,
          height: form.height || undefined,
          weight: form.weight || undefined,
          city: form.city || undefined,
          occupation: occupationList.value.join(',') || undefined,
          hobbies: hobbyList.value.join(',') || undefined
        }
        // 去掉所有 undefined/null 字段，避免覆盖现有值
        const cleaned = {}
        for (const k of Object.keys(data)) {
          if (data[k] !== undefined && data[k] !== null && data[k] !== '') cleaned[k] = data[k]
        }
        if (Object.keys(cleaned).length) {
          await updateUser(cleaned)
          // 同步本地
          const info = { ...(userStore.userInfo || {}), ...cleaned }
          userStore.setUserInfo(info)
        }
        ElMessage.success('资料已保存，快去登录吧！')
      } catch (e) {
        ElMessage.info('资料已记录，登录后即可查看')
      }
    } else {
      ElMessage.info('请登录后完善资料')
    }
    setTimeout(() => router.replace('/login'), 700)
  } finally {
    loading.value = false
  }
}

const fallbackHobbies = [
  { id: 1, name: '摄影', icon: '📷', category: '艺术', sort: 10 },
  { id: 2, name: '绘画', icon: '🎨', category: '艺术', sort: 20 },
  { id: 3, name: '音乐', icon: '🎵', category: '艺术', sort: 30 },
  { id: 4, name: '吉他', icon: '🎸', category: '艺术', sort: 40 },
  { id: 5, name: '钢琴', icon: '🎹', category: '艺术', sort: 50 },
  { id: 6, name: '唱歌', icon: '🎤', category: '艺术', sort: 60 },
  { id: 7, name: '跳舞', icon: '💃', category: '艺术', sort: 70 },
  { id: 8, name: '电影', icon: '🎬', category: '娱乐', sort: 110 },
  { id: 9, name: '追剧', icon: '📺', category: '娱乐', sort: 120 },
  { id: 10, name: '小说', icon: '📖', category: '娱乐', sort: 130 },
  { id: 11, name: '游戏', icon: '🎮', category: '娱乐', sort: 140 },
  { id: 12, name: '剧本杀', icon: '🎭', category: '娱乐', sort: 150 },
  { id: 13, name: '桌游', icon: '🎲', category: '娱乐', sort: 160 },
  { id: 14, name: '美食', icon: '🍜', category: '美食', sort: 210 },
  { id: 15, name: '咖啡', icon: '☕', category: '美食', sort: 220 },
  { id: 16, name: '烘焙', icon: '🍰', category: '美食', sort: 230 },
  { id: 17, name: '烹饪', icon: '🍳', category: '美食', sort: 240 },
  { id: 18, name: '旅行', icon: '✈️', category: '旅行', sort: 310 },
  { id: 19, name: '徒步', icon: '🥾', category: '户外', sort: 320 },
  { id: 20, name: '露营', icon: '🏕️', category: '户外', sort: 330 },
  { id: 21, name: '登山', icon: '⛰️', category: '户外', sort: 340 },
  { id: 22, name: '骑行', icon: '🚴', category: '户外', sort: 350 },
  { id: 23, name: '跑步', icon: '🏃', category: '运动', sort: 410 },
  { id: 24, name: '健身', icon: '🏋️', category: '运动', sort: 420 },
  { id: 25, name: '瑜伽', icon: '🧘', category: '运动', sort: 430 },
  { id: 26, name: '游泳', icon: '🏊', category: '运动', sort: 440 },
  { id: 27, name: '篮球', icon: '🏀', category: '运动', sort: 450 },
  { id: 28, name: '足球', icon: '⚽', category: '运动', sort: 460 },
  { id: 29, name: '羽毛球', icon: '🏸', category: '运动', sort: 470 },
  { id: 30, name: '乒乓球', icon: '🏓', category: '运动', sort: 480 },
  { id: 31, name: '网球', icon: '🎾', category: '运动', sort: 490 },
  { id: 32, name: '宠物', icon: '🐶', category: '生活', sort: 610 },
  { id: 33, name: '养猫', icon: '🐱', category: '生活', sort: 620 },
  { id: 34, name: '养花', icon: '🌷', category: '生活', sort: 630 },
  { id: 35, name: '手工', icon: '🧵', category: '生活', sort: 640 },
  { id: 36, name: '读书', icon: '📚', category: '学习', sort: 710 },
  { id: 37, name: '写作', icon: '✍️', category: '学习', sort: 720 },
  { id: 38, name: '编程', icon: '💻', category: '科技', sort: 810 },
  { id: 39, name: '数码', icon: '📱', category: '科技', sort: 820 },
  { id: 40, name: 'AI', icon: '🤖', category: '科技', sort: 830 },
  { id: 41, name: '投资', icon: '📈', category: '学习', sort: 840 },
  { id: 42, name: '理财', icon: '💰', category: '学习', sort: 850 },
  { id: 43, name: '动漫', icon: '🎌', category: '娱乐', sort: 930 },
  { id: 44, name: '展览', icon: '🖼️', category: '艺术', sort: 940 },
  { id: 45, name: '话剧', icon: '🎭', category: '艺术', sort: 950 },
  { id: 46, name: '博物馆', icon: '🏛️', category: '文化', sort: 960 },
  { id: 47, name: '钓鱼', icon: '🎣', category: '户外', sort: 1100 },
  { id: 48, name: '飞盘', icon: '🥏', category: '运动', sort: 1180 },
  { id: 49, name: '多肉', icon: '🌵', category: '生活', sort: 1200 },
  { id: 50, name: '插花', icon: '💐', category: '生活', sort: 1210 },
  { id: 51, name: '短视频', icon: '📹', category: '娱乐', sort: 1560 },
  { id: 52, name: '直播', icon: '📡', category: '娱乐', sort: 1570 },
  { id: 53, name: '脱口秀', icon: '🎙️', category: '娱乐', sort: 1620 }
]
const fallbackOccupations = [
  { id: 1, name: '学生', icon: '🎓', category: '学生', sort: 10 },
  { id: 2, name: '研究生', icon: '📚', category: '学生', sort: 20 },
  { id: 3, name: '前端开发', icon: '💻', category: '互联网', sort: 100 },
  { id: 4, name: '后端开发', icon: '🖥️', category: '互联网', sort: 110 },
  { id: 5, name: '全栈开发', icon: '⚙️', category: '互联网', sort: 120 },
  { id: 6, name: '产品经理', icon: '📱', category: '互联网', sort: 160 },
  { id: 7, name: 'UI设计师', icon: '🎨', category: '互联网', sort: 170 },
  { id: 8, name: '设计师', icon: '🎨', category: '文化', sort: 190 },
  { id: 9, name: '运营', icon: '📊', category: '互联网', sort: 240 },
  { id: 10, name: '新媒体运营', icon: '📣', category: '互联网', sort: 250 },
  { id: 11, name: '市场', icon: '📢', category: '市场', sort: 300 },
  { id: 12, name: '销售', icon: '💼', category: '市场', sort: 340 },
  { id: 13, name: '银行职员', icon: '🏦', category: '金融', sort: 410 },
  { id: 14, name: '会计师', icon: '🧾', category: '金融', sort: 460 },
  { id: 15, name: '律师', icon: '⚖️', category: '法律', sort: 510 },
  { id: 16, name: '公务员', icon: '🏛️', category: '政府', sort: 530 },
  { id: 17, name: '事业编', icon: '🏛️', category: '政府', sort: 540 },
  { id: 18, name: '医生', icon: '👨‍⚕️', category: '医疗', sort: 610 },
  { id: 19, name: '护士', icon: '👩‍⚕️', category: '医疗', sort: 620 },
  { id: 20, name: '老师', icon: '👩‍🏫', category: '教育', sort: 710 },
  { id: 21, name: '教授', icon: '👨‍🏫', category: '教育', sort: 720 },
  { id: 22, name: '幼师', icon: '🧒', category: '教育', sort: 730 },
  { id: 23, name: '健身教练', icon: '💪', category: '运动', sort: 770 },
  { id: 24, name: '演员', icon: '🎭', category: '文化', sort: 910 },
  { id: 25, name: '主播', icon: '🎥', category: '文化', sort: 930 },
  { id: 26, name: '博主', icon: '📸', category: '文化', sort: 940 },
  { id: 27, name: 'UP主', icon: '📹', category: '文化', sort: 950 },
  { id: 28, name: '自媒体', icon: '📱', category: '文化', sort: 960 },
  { id: 29, name: '摄影师', icon: '📷', category: '文化', sort: 990 },
  { id: 30, name: '作家', icon: '📖', category: '文化', sort: 1050 },
  { id: 31, name: '编辑', icon: '📰', category: '文化', sort: 1070 },
  { id: 32, name: '记者', icon: '🎤', category: '媒体', sort: 1080 },
  { id: 33, name: '翻译', icon: '🌐', category: '语言', sort: 1090 },
  { id: 34, name: '建筑师', icon: '🏗️', category: '建筑', sort: 1110 },
  { id: 35, name: '室内设计师', icon: '🏠', category: '建筑', sort: 1120 },
  { id: 36, name: '机械工程师', icon: '⚙️', category: '制造', sort: 1210 },
  { id: 37, name: '厨师', icon: '👨‍🍳', category: '服务', sort: 1310 },
  { id: 38, name: '咖啡师', icon: '☕', category: '服务', sort: 1330 },
  { id: 39, name: '服装设计师', icon: '👗', category: '时尚', sort: 1390 },
  { id: 40, name: '自由职业', icon: '🎨', category: '自由职业', sort: 1510 },
  { id: 41, name: '自由插画师', icon: '🖼️', category: '自由职业', sort: 1520 },
  { id: 42, name: '自由设计师', icon: '🎨', category: '自由职业', sort: 1530 },
  { id: 43, name: '自由开发者', icon: '💻', category: '自由职业', sort: 1540 },
  { id: 44, name: '创业者', icon: '🚀', category: '创业者', sort: 1610 },
  { id: 45, name: '个体户', icon: '🏪', category: '创业者', sort: 1620 },
  { id: 46, name: '退休', icon: '🌴', category: '其他', sort: 1710 },
  { id: 47, name: '全职妈妈', icon: '👶', category: '家庭', sort: 1730 },
  { id: 48, name: '全职爸爸', icon: '👶', category: '家庭', sort: 1740 },
  { id: 49, name: '军人', icon: '🎖️', category: '政府', sort: 1770 },
  { id: 50, name: '警察', icon: '👮', category: '政府', sort: 1780 },
  { id: 51, name: '程序员', icon: '👨‍💻', category: '互联网', sort: 1870 },
  { id: 52, name: '数据分析师', icon: '📊', category: '互联网', sort: 1880 },
  { id: 53, name: 'AI工程师', icon: '🤖', category: '互联网', sort: 1900 }
]

/* ----------------------------------------------------------------
   注册后的设置页：不请求后端接口（避免未登录时的 401 → 拦截器强制跳登录）
   直接使用组件内置的完整字典，共 106 个标签，覆盖学生/职场常见选项。
   ---------------------------------------------------------------- */
function loadDicts() {
  hobbyDict.value = fallbackHobbies
  occupationDict.value = fallbackOccupations
  dictLoading.value = false
}

/* onMounted：只做本地字典初始化，不发任何网络请求，因此不会触发 401 跳登录 */
onMounted(() => {
  loadDicts()
})
</script>

<style lang="scss" scoped>
.complete-profile-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  background: linear-gradient(135deg, #c4a8ff 0%, #ff9ec4 100%);
  overflow-x: hidden;
  padding: 40px 20px 60px;
}
.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(8px);
  opacity: 0.55;
  pointer-events: none;
  animation: floatMove 9s ease-in-out infinite;
}
.blob-1 {
  width: 240px; height: 240px;
  background: radial-gradient(circle, #fff 0%, rgba(255,255,255,0) 70%);
  top: 6%; right: 8%;
}
.blob-2 {
  width: 180px; height: 180px;
  background: radial-gradient(circle, #ffd1e8 0%, rgba(255,209,232,0) 70%);
  bottom: 10%; left: 10%;
  animation-delay: 1.5s;
}
.blob-3 {
  width: 120px; height: 120px;
  background: radial-gradient(circle, #e9d5ff 0%, rgba(233,213,255,0) 70%);
  top: 30%; left: 22%;
  animation-delay: 3s;
}
.blob-4 {
  width: 90px; height: 90px;
  background: radial-gradient(circle, #ffe4f1 0%, rgba(255,228,241,0) 70%);
  bottom: 28%; right: 24%;
  animation-delay: 4.5s;
}
@keyframes floatMove {
  0%,100% { transform: translateY(0); }
  50%     { transform: translateY(-14px); }
}

.cp-card {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 520px;
  background: rgba(255,255,255,0.97);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  padding: 36px 38px 30px;
  box-shadow: 0 24px 60px rgba(168,85,247,0.28);
  animation: cardIn 0.7s cubic-bezier(0.22,1,0.36,1);
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(30px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.cp-brand { text-align: center; margin-bottom: 20px; }
.cp-brand .cp-logo {
  width: 54px; height: 54px;
  margin: 0 auto 8px;
  border-radius: 16px;
  background: linear-gradient(135deg, #ff6b9d 0%, #a855f7 100%);
  display: flex; align-items: center; justify-content: center;
  font-size: 26px;
  color: #fff;
  box-shadow: 0 10px 24px rgba(255,107,157,0.45);
}
.cp-brand .cp-title {
  font-size: 24px; font-weight: 800; margin: 0 0 5px;
}
.cp-brand .cp-sub {
  font-size: 13.5px; color: #9A9AAA; margin: 0 0 16px;
}
.gradient-text {
  background: linear-gradient(135deg, #ec4899 0%, #a855f7 50%, #5B8DEF 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}

/* 进度条 */
.cp-step {
  position: relative;
  display: flex; align-items: center; justify-content: center;
  gap: 6px;
  padding: 10px 20px;
  margin: 0 auto;
  width: fit-content;
}
.cp-step .step-dot {
  width: 18px; height: 18px; border-radius: 50%;
  background: #E5E7EB;
  z-index: 2;
}
.cp-step .step-dot.done { background: #10B981; box-shadow: 0 0 0 4px rgba(16,185,129,0.18); }
.cp-step .step-dot.active {
  background: linear-gradient(135deg, #ff6b9d 0%, #a855f7 100%);
  box-shadow: 0 0 0 4px rgba(168,85,247,0.2), 0 0 16px rgba(168,85,247,0.5);
  animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse {
  0%,100% { transform: scale(1); }
  50%     { transform: scale(1.1); }
}
.cp-step .step-line {
  width: 46px; height: 4px;
  background: #E5E7EB;
  border-radius: 2px;
}
.cp-step .step-line.done { background: #10B981; }
.cp-step .step-labels {
  position: absolute;
  top: 30px; left: 50%; transform: translateX(-50%);
  display: flex; justify-content: space-between;
  width: calc(18px * 3 + 46px * 2 + 6px * 2 + 40px);
  padding: 0 20px;
  font-size: 11.5px;
  color: #9A9AAA;
  font-weight: 500;
  white-space: nowrap;
}
.cp-step .step-labels span:nth-child(1) { color: #10B981; }
.cp-step .step-labels span:nth-child(2) { color: #a855f7; font-weight: 600; }

.cp-form { padding-top: 22px; }

.cp-actions {
  display: flex; flex-direction: column; gap: 12px;
  margin-top: 18px;
}
.skip-btn {
  width: 100%; height: 44px;
  border: 1.5px solid #E5E7EB;
  background: rgba(22, 26, 52, 0.75);
  border-radius: 14px;
  color: #6B7280;
  font-size: 14.5px; font-weight: 600;
  cursor: pointer;
  transition: all 0.25s;
}
.skip-btn:hover {
  border-color: #c4b5fd;
  color: #7E22CE;
  background: linear-gradient(135deg, #fff 0%, #FAF5FF 100%);
}
.save-btn {
  width: 100%; height: 50px;
  border: none;
  border-radius: 14px;
  background: linear-gradient(135deg, #ff6b9d 0%, #a855f7 100%);
  color: #fff;
  font-size: 16px; font-weight: 700; letter-spacing: 1px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 8px 22px rgba(255,107,157,0.35);
  display: flex; align-items: center; justify-content: center;
}
.save-btn:hover:not(.loading) {
  transform: translateY(-2px);
  box-shadow: 0 12px 28px rgba(168,85,247,0.45);
}
.save-btn.loading { cursor: wait; }
.loader {
  width: 22px; height: 22px;
  border: 2.5px solid rgba(255,255,255,0.4);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spinSlow 0.8s linear infinite;
}
@keyframes spinSlow { to { transform: rotate(360deg); } }

.cp-tip {
  text-align: center;
  font-size: 12px;
  color: #9A9AAA;
  margin: 14px 0 0;
}
.age-display {
  margin-top: 8px;
  padding: 8px 14px;
  background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 30%, #FCE7F3 100%);
  border-radius: 10px;
  font-size: 12.5px;
  color: #78350F;
  b { color: #B45309; font-size: 14px; margin: 0 2px; }
  .age-tip { color: #92400E; font-size: 11.5px; opacity: 0.8; margin-left: 6px; }
}
.age-display.age-empty {
  background: #F9FAFB;
  color: #9CA3AF;
  border: 1px dashed #E5E7EB;
}

.copyright {
  position: relative;
  z-index: 2;
  margin-top: 24px;
  font-size: 12px;
  color: rgba(255,255,255,0.85);
}

/* ===== 复用 EditProfileView 的选择器样式 ===== */
.picker-field { display: flex; align-items: flex-start; gap: 10px; width: 100%; }
.picker-selected {
  flex: 1; min-height: 40px;
  display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
  padding: 8px 12px;
  background: linear-gradient(135deg, #faf5ff 0%, #fff0f5 100%);
  border: 1px dashed #d8b4fe;
  border-radius: 10px;
}
.hobby-selected { border-color: #f9a8d4; background: linear-gradient(135deg, #fdf2f8 0%, #faf5ff 100%); }
.selected-tag {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 4px 10px; border-radius: 999px;
  background: rgba(139, 92, 246, 0.15); color: #c4b5fd;
  font-size: 13px; font-weight: 500;
  box-shadow: 0 1px 3px rgba(168,85,247,0.12);
  .remove { cursor: pointer; font-size: 12px; &:hover { color: #f43f5e; } }
}
.hobby-tag-pretty {
  background: linear-gradient(135deg, #fff0f5 0%, #f3e8ff 100%);
  color: #a855f7;
}
.picker-count {
  margin-left: auto;
  font-size: 12px; color: #8b8b9c;
  &.full { color: #f43f5e; font-weight: 600; }
}
.picker-empty {
  flex: 1; padding: 8px 12px;
  background: #fafafa; border-radius: 10px;
  font-size: 13px; color: #9a9aaa;
  border: 1px dashed #e5e7eb;
}
.picker-btn {
  flex-shrink: 0;
  display: flex; align-items: center; gap: 5px;
  border-radius: 10px !important;
  font-weight: 600;
  border-color: #c4b5fd !important;
  color: #7e22ce !important;
  background: linear-gradient(135deg, #fff 0%, #faf5ff 100%) !important;
  &:hover {
    background: linear-gradient(135deg, #faf5ff 0%, #f3e8ff 100%) !important;
    color: #6d28d9 !important;
  }
  .el-icon { font-size: 15px; }
}
.hobby-btn {
  border-color: #f9a8d4 !important;
  color: #be185d !important;
  background: linear-gradient(135deg, #fff 0%, #fdf2f8 100%) !important;
  &:hover {
    background: linear-gradient(135deg, #fdf2f8 0%, #fce7f3 100%) !important;
    color: #9d174d !important;
  }
}
.loader-inline {
  width: 14px; height: 14px;
  border: 2px solid rgba(168,85,247,0.2);
  border-top-color: #a855f7;
  border-radius: 50%;
  animation: spinSlow 0.8s linear infinite;
  display: inline-block; vertical-align: -2px; margin-right: 6px;
}

:deep(.el-form-item) { margin-bottom: 16px; }
:deep(.el-form-item__label) {
  font-weight: 600; color: #4A4A5A; font-size: 14px;
  padding-bottom: 4px;
}
:deep(.el-input__wrapper),
:deep(.el-date-editor.el-input__wrapper),
:deep(.el-input-number .el-input__wrapper) {
  padding: 4px 14px;
  border-radius: 12px !important;
}
:deep(.el-input-number) { width: 100% !important; }

/* ================== 响应式 ================== */
@media (max-width: 767px) {
  .complete-profile-page { padding: 24px 14px 40px; min-height: 100dvh; }
  .cp-card { max-width: 100%; padding: 22px 18px 20px; border-radius: 20px; }
  .cp-brand .cp-title { font-size: 20px; }
  .cp-brand .cp-sub { font-size: 12.5px; }
  .save-btn { height: 46px; font-size: 15px; }
  .skip-btn { height: 42px; font-size: 14px; }
  :deep(.el-form-item) { margin-bottom: 14px; }
  :deep(.el-form-item__label) { font-size: 13px; }
  .cp-step .step-labels {
    width: calc(16px * 3 + 36px * 2 + 6px * 2 + 40px);
    font-size: 10.5px;
    padding: 0 20px;
  }
  .cp-step .step-line { width: 36px; }
  .picker-field { flex-wrap: wrap; }
  .picker-btn { width: 100%; justify-content: center; }
}
@media (max-width: 479px) {
  .cp-card {
    border-radius: 18px 18px 0 0;
    width: 100%;
    margin: 10px 0 0;
    padding: 18px 14px 20px;
  }
}
</style>

<style lang="scss">
/* ============================================================
   个人信息设置页 - 职业/爱好弹窗（Teleport → 全局样式）
   ============================================================ */
.el-dialog.dict-dialog {
  /* 位置：块级水平居中 + 顶部留 5vh 安全边 */
  margin: 5vh auto 0 !important;
  top: 0 !important;
  left: auto !important;
  right: auto !important;
  transform: none !important;
  /* 尺寸 */
  width: min(680px, 94vw) !important;
  max-width: min(680px, 94vw) !important;
  max-height: 90vh !important;
  height: auto !important;
  /* Flex 列布局 */
  display: flex !important;
  flex-direction: column !important;
  align-items: stretch !important;
  overflow: hidden !important;
  box-sizing: border-box !important;
  border-radius: 16px !important;
  padding: 0 !important;
  background: rgba(22, 26, 52, 0.75);
}
.el-dialog.dict-dialog.hobby-dialog {
  width: min(720px, 94vw) !important;
  max-width: min(720px, 94vw) !important;
}
.el-dialog.dict-dialog .el-dialog__header {
  padding: 18px 24px 10px !important;
  margin: 0 !important;
  flex: 0 0 auto !important;
  border-bottom: 1px solid #f3f4f6;
}
.el-dialog.dict-dialog .el-dialog__title {
  font-size: 17px; font-weight: 700; color: #2d2d3a;
}
.el-dialog.dict-dialog .el-dialog__body {
  flex: 1 1 auto !important;
  min-height: 0 !important;
  max-height: calc(90vh - 130px) !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  padding: 16px 24px 10px !important;
  margin: 0 !important;
  scrollbar-width: thin;
  scrollbar-color: #e5e7eb transparent;
}
.el-dialog.dict-dialog .el-dialog__body::-webkit-scrollbar { width: 6px; }
.el-dialog.dict-dialog .el-dialog__body::-webkit-scrollbar-thumb {
  background: #e5e7eb; border-radius: 3px;
}
.el-dialog.dict-dialog .el-dialog__body::-webkit-scrollbar-thumb:hover { background: #c4b5fd; }
.el-dialog.dict-dialog .el-dialog__footer {
  padding: 10px 24px 16px !important;
  flex: 0 0 auto !important;
}

.dialog-search { margin-bottom: 12px; }
.dialog-search .el-input__wrapper {
  border-radius: 10px;
  box-shadow: 0 0 0 1px #e5e7eb;
  &:hover { box-shadow: 0 0 0 1px #c4b5fd; }
  &.is-focus { box-shadow: 0 0 0 2px #a855f7; }
}
.dialog-selected-bar {
  display: flex; align-items: center; gap: 8px;
  padding: 10px 14px;
  background: linear-gradient(135deg, #faf5ff 0%, #fff0f5 100%);
  border-radius: 10px;
  margin-bottom: 12px; min-height: 44px;
  .bar-label { font-size: 13px; color: #6b21a8; font-weight: 600;
    b { color: #7e22ce; font-size: 15px; &.full { color: #f43f5e; } }
  }
  .bar-tags { display: flex; flex-wrap: wrap; gap: 6px; flex: 1; }
  .bar-hint { font-size: 12px; color: #9a9aaa; }
}
.dict-dialog.hobby-dialog .dialog-selected-bar {
  background: linear-gradient(135deg, #fdf2f8 0%, #faf5ff 100%);
  .bar-label { color: #9d174d; b { color: #be185d; &.full { color: #f43f5e; } } }
}
.dialog-scroll {
  max-height: 400px;
  overflow-y: auto;
  padding: 4px 4px 4px 0;
}
.dict-grid { display: flex; flex-direction: column; gap: 14px; }
.dict-cat {
  display: flex; flex-direction: column; gap: 8px;
  padding: 10px 12px;
  background: #fafbff;
  border-radius: 10px;
  border: 1px solid #eef0ff;
}
.dict-cat-title {
  font-size: 12px; font-weight: 700; color: #6b51b8;
  padding-left: 8px;
  border-left: 3px solid #a855f7;
  line-height: 1;
}
.dict-chips { display: flex; flex-wrap: wrap; gap: 7px; }
.dict-chip {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 6px 11px;
  background: rgba(22, 26, 52, 0.75);
  border: 1px solid #e5e7eb;
  border-radius: 999px;
  font-size: 12.5px; color: #4a4a5a;
  cursor: pointer;
  transition: all 0.18s ease;
  user-select: none;
  .chip-icon { font-size: 13px; line-height: 1; }
  .chip-name { line-height: 1; }
  .chip-cat-tag {
    margin-left: 4px;
    padding: 1px 6px;
    font-size: 10px; color: #8b8b9c;
    background: #f3f4f6;
    border-radius: 6px;
  }
  &:hover:not(.disabled) {
    border-color: #c4b5fd;
    color: #6d28d9;
    transform: translateY(-1px);
    box-shadow: 0 2px 6px rgba(168,85,247,0.12);
  }
  &.active {
    background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
    color: #fff;
    border-color: transparent;
    box-shadow: 0 3px 10px rgba(168,85,247,0.28);
    .chip-cat-tag {
      color: rgba(255,255,255,0.8);
      background: rgba(255,255,255,0.2);
    }
    &:hover { color: #fff; }
  }
  &.disabled {
    opacity: 0.35;
    cursor: not-allowed;
    background: #f3f4f6;
  }
}
.hobby-chip {
  padding: 6px 12px;
  background: linear-gradient(135deg, #ffffff 0%, #fff5fb 100%);
  border-color: #fce7f3;
  color: #831843;
  &:hover:not(.disabled) {
    border-color: #f9a8d4;
    color: #be185d;
  }
  &.active {
    background: linear-gradient(135deg, #ec4899 0%, #a855f7 100%);
    color: #fff;
    border-color: transparent;
    box-shadow: 0 3px 10px rgba(236,72,153,0.28);
  }
}
.search-results { padding: 4px 2px; }
.no-result {
  text-align: center;
  padding: 30px;
  color: #9a9aaa;
  font-size: 13px;
}
.dialog-footer {
  display: flex; align-items: center; justify-content: space-between;
  .footer-right { display: flex; gap: 10px; }
}

@media (max-width: 767px) {
  .el-dialog.dict-dialog {
    margin: 4vh auto 0 !important;
    top: 0 !important;
    max-height: 92vh !important;
    width: 94% !important;
  }
  .el-dialog.dict-dialog .el-dialog__body {
    padding: 14px 14px 8px !important;
    max-height: calc(92vh - 124px) !important;
  }
  .el-dialog.dict-dialog .el-dialog__header { padding: 14px 16px 8px !important; }
  .el-dialog.dict-dialog .el-dialog__footer { padding: 8px 16px 14px !important; }
  .dialog-scroll { max-height: 320px; }
  .dict-cat-title { font-size: 11.5px; }
  .dict-chip { font-size: 12px; padding: 5px 9px; }
  .dialog-selected-bar { flex-wrap: wrap; }
}
</style>