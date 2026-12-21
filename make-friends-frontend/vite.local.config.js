// 本地运行覆盖配置：保持 GitHub 原版 vite.config.js 不变，
// 仅把后端/AI 服务指向本机实际端口（AI 因 5000 被占用改用 5001）。
import { defineConfig } from 'vite'
import base from './vite.config.js'

export default defineConfig({
  ...base,
  server: {
    ...base.server,
    proxy: {
      '/api': {
        ...base.server.proxy['/api'],
        target: 'http://localhost:8080'
      },
      '/ai-chat-api': {
        ...base.server.proxy['/ai-chat-api'],
        target: 'http://localhost:5001'
      },
      '/ws': {
        ...base.server.proxy['/ws'],
        target: 'ws://localhost:8080'
      }
    }
  }
})
