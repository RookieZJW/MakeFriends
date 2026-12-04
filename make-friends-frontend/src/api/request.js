import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const service = axios.create({
  baseURL: '/api',
  timeout: 60000
})

// 请求拦截器：携带 token
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['satoken'] = token
    }
    // AI 接口需要调 LLM，冷启动+重试需要更长时间
    if (config.url && config.url.startsWith('/ai/')) {
      config.timeout = 120000
    }
    // 上传文件也放宽
    if (config.url && (config.url.startsWith('/upload') || config.url.startsWith('/files/'))) {
      config.timeout = Math.max(config.timeout || 0, 120000)
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：统一处理错误
service.interceptors.response.use(
  (response) => {
    const res = response.data
    // 如果是文件流等非 JSON 直接返回
    if (response.config.responseType === 'blob') {
      return response
    }
    if (res.code === undefined) {
      // 非标准返回，直接返回 data
      return res
    }
    if (res.code !== 200) {
      ElMessage.error(res.msg || res.message || '请求失败')
      if (res.code === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
        router.push('/login')
      }
      return Promise.reject(new Error(res.msg || res.message || 'Error'))
    }
    return res
  },
  (error) => {
    // 1) 心跳 / 轮询类接口：如果 URL 命中关键字，统一静默，不弹 toast
    //    避免网络抖动 / 电脑休眠唤醒时，Nginx 先断连（ERR_CONNECTION_CLOSED）
    //    被 ElMessage 弹成一堆红色错误吓用户
    const url = (error.config && error.config.url) || ''
    const silentUrls = ['/user/heartbeat', '/user/chat-theme', '/chat/unread-count', '/ws', 'cdn-cgi/rum']
    const isSilent = silentUrls.some((u) => url.includes(u))

    const status = error.response && error.response.status

    // 2) 网络层断开（无 response）：统一判定为离线/抖动，非用户强报错场景
    const isNetworkBreak = !status && (
      (error.code === 'ECONNABORTED') ||
      (error.code === 'ERR_NETWORK') ||
      (error.message && (error.message.includes('timeout') || error.message.includes('Network Error') || error.message.includes('CONNECTION_CLOSED')))
    )

    if (isSilent) return Promise.reject(error)

    if (status === 401) {
      ElMessage.error('登录已过期，请重新登录')
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      router.push('/login')
    } else if (status === 404) {
      ElMessage.error('请求的资源不存在')
    } else if (status >= 500) {
      ElMessage.error('服务器开小差了，请稍后再试')
    } else if (!isNetworkBreak) {
      ElMessage.error(error.message || '网络异常')
    }
    // isNetworkBreak 为 true 时也静默（用户没网/刚唤醒电脑，不骚扰）
    return Promise.reject(error)
  }
)

export default service
