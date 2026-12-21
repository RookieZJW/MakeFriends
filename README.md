<!-- ===== 搭伴 · GitHub 仓库 Banner ===== -->
<p align="center">
  <img alt="搭伴 Logo" src="https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=minimalist%20pink%20blue%20gradient%20love%20heart%20logo%20two%20connected%20circles%20warm%20friendly%20campus%20vibe%20flat%20design%20clean%20white%20background&image_size=square" width="96" style="border-radius:24px"/>
</p>
<h1 align="center">搭伴 · 校园青年互动社区</h1>
<p align="center">
  <b>校园好搭伴，生活不孤单</b> · Campus friends & dating platform
</p>
<p align="center">
  <a href="https://rokbj.me"><img alt="Live Demo" src="https://img.shields.io/badge/🌐%20Live%20Demo-rokbj.me-ff6b9d?style=for-the-badge"/></a>
  <a href="#特色功能亮点"><img alt="Features" src="https://img.shields.io/badge/✨%20Features-20%2B-4cc9f0?style=for-the-badge"/></a>
  <a href="#生产部署"><img alt="Deploy" src="https://img.shields.io/badge/🚀%20Deploy-One%20Click-80ed99?style=for-the-badge"/></a>
</p>
<p align="center">
  <img alt="Spring Boot" src="https://img.shields.io/badge/Spring%20Boot-3.3.x-6DB33F?logo=spring-boot&logoColor=white"/>
  <img alt="Vue 3" src="https://img.shields.io/badge/Vue-3.x-42B883?logo=vue.js&logoColor=white"/>
  <img alt="Vite" src="https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white"/>
  <img alt="MySQL" src="https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white"/>
  <img alt="Redis" src="https://img.shields.io/badge/Redis-7-red?logo=redis&logoColor=white"/>
  <img alt="Sa-Token" src="https://img.shields.io/badge/Sa--Token-Auth-2563eb"/>
  <img alt="Resilience4j" src="https://img.shields.io/badge/Resilience4j-Rate%2FLimit%2FCB-ff6b6b"/>
  <img alt="WebSocket" src="https://img.shields.io/badge/WebSocket-Chat-00b894"/>
  <img alt="MinIO" src="https://img.shields.io/badge/MinIO-Object%20Storage-C72E49?logo=minio&logoColor=white"/>
  <img alt="Ollama" src="https://img.shields.io/badge/Ollama-qwen3.8%3A27b-000000?logo=ollama&logoColor=white"/>
  <img alt="Flask" src="https://img.shields.io/badge/Flask-AI%20Service-000000?logo=flask&logoColor=white"/>
  <img alt="Cloudflare" src="https://img.shields.io/badge/Cloudflare-Tunnel-E57E22?logo=cloudflare"/>
  <img alt="Nginx" src="https://img.shields.io/badge/Nginx-Reverse%20Proxy-009639?logo=nginx&logoColor=white"/>
</p>

---

## 🌏 项目介绍 · Project Intro

**【中文】**「搭伴」是一个面向高校校园青年的现代化互动社区平台。基于 **Spring Boot 3 + Vue 3 + MySQL 8 + Redis + MinIO + 本地 Ollama** 构建，集 **默契匹配推荐、动态图文广场（瀑布流 + 沉浸式详情）、二级评论互动、实时 WebSocket 聊天（7 套皮肤主题 + 表情包 + 懒加载 + 关系档案侧栏）、AI 伙伴（Markdown 富文本排版）、资料编辑、用户筛选、MinIO 对象存储图片** 于一体；全站采用浅色校园风设计（`#4C6FFF` / `#FF7A9A` / `#7C6EF0`）与「晨雾极光」动态背景。并内置 **Redis 缓存 + 数据库连接池 + 复合索引 + Resilience4j 熔断限流重试 + IP 限流 + 登录失败锁定** 三层防护架构，配合 Cloudflare Tunnel + Nginx 可实现**本地电脑一键公网部署**。

**【English】** **DaBan (搭伴 / "Buddy-Match")** is a modern campus social & dating community platform for college students. Built with **Spring Boot 3 + Vue 3 + MySQL 8 + Redis + MinIO + local Ollama**, it ships with: 3D chemistry matching, masonry-style dynamics feed with immersive detail view, 2-level comments, real-time WebSocket chat (7 themes / emoji panel / lazy-loaded history / relationship profile sidebar), an AI companion with Markdown-rich replies, profile editor, user filters, and **MinIO object storage for all images**. A light campus-style theme (`#4C6FFF` / `#FF7A9A` / `#7C6EF0`) and an animated "morning-mist aurora" background run across the whole app. It also has a **3-layer defense architecture** (Redis cache + HikariCP/Indexes + Resilience4j CB/RateLimit/Retry + IP throttle + login lock) and ships with **one-click Cloudflare Tunnel + Nginx deployment scripts**.

> 🎯 **线上演示 Live Demo**：**[https://rokbj.me](https://rokbj.me)**
> 🧪 **测试账号**：`13800000001` / `Test123456`（共 10 个：0001~0010，中文昵称）
> 🖼 **图片存储**：全部动态配图与用户头像存于 **MinIO**（桶 `make-friends`），本地加载毫秒级
> 🤖 **AI 伙伴**：本地 Ollama `qwen3.8:27b` + Flask AI 服务，回复支持 Markdown 排版
> 🛡 **三层防护**：稳定抗并发 · 防暴力破解 · 防数据库雪崩
> 📦 **本地即部署**：Cloudflare Tunnel + Nginx + PowerShell 一键启停（详见 `deploy/` 目录）

---

## ✨ 功能一览 · Features


| 模块 | 核心能力 |
|---|---|
| 🔐 登录注册 | 手机号 + 密码注册 / 登录，Sa-Token 会话管理 |
| 👤 用户中心 | 头像 / 昵称 / 性别 / 生日 / 城市 / 个人简介 / 爱好标签 / 职业，编辑资料 |
| 💘 默契匹配 | 喜欢 / 取消喜欢 / 被喜欢 / 互关列表；**三维默契度算法**（性格契合40%+兴趣相似35%+聊天频率25%）；双向喜欢自动建会话 |
| 📝 动态广场 | 图文动态发布、**瀑布流布局**（1/2 列自适应 + 渐变骨架屏）、**沉浸式详情页**（sticky 媒体舞台 + 缩略图切换）、点赞 / 取消、**二级评论系统**（仅两层结构）、审核状态 |
| 💬 实时聊天 | WebSocket 推送 / HTTP 双保险轮询、未读计数、**7 套皮肤主题**、**分类表情包**（最近使用）、**历史消息 20 条分页懒加载**、右键撤回（2 分钟内）、**「TA 的档案」关系侧栏**（默契度 / 共同点 / 聊天记忆 / 动态破冰话题） |
| 🤖 AI 伙伴 | 本地 Ollama `qwen3.8:27b` 驱动的角色化对话，自定义人设，**Markdown 富文本排版**（标题 / 列表 / 引用 / 代码块 / 表格），流式与非流式双通道 |
| 🔍 用户筛选 | 按性别 / 城市 / 爱好 / 职业 / 年龄筛选推荐用户卡片 |
| 🖼 图片存储 | **MinIO 对象存储**（桶 `make-friends`）：动态配图 `dynamics/`、用户头像 `avatars/`、新上传 `images/`；桶公开读，`<img>` 匿名直连，加载约 9ms；上传接口失败自动回退本地磁盘 |
| 🎨 全站视觉 | 浅色校园风统一色板（`#4C6FFF` / `#FF7A9A` / `#7C6EF0`）、**「晨雾极光」动态背景**（有机光晕 + 丝绸光带 + 星尘光点 + 细腻点阵 + 噪点）、认证页透出全局背景、尊重 `prefers-reduced-motion` |
| 🛡 安全防护 | **第①层**：Redis 缓存热点数据 + Sa-Token Redis 持久化；**第②层**：HikariCP 连接池（50连接）+ MySQL 复合索引；**第③层**：Resilience4j 熔断 / 重试 + IP 限流（180次/分钟） + 登录失败锁定（5次/60秒→锁10分钟） |
| 🌍 一键外网部署 | Cloudflare Tunnel 免费内网穿透，配合 Nginx 反向代理，本地电脑即可公网访问 **https://rokbj.me** |

> 🔮 未来规划：二手交易市场、拼单/搭饭/搭自习、校园活动、失物招领等校园场景；实时数字人视频对话（已完成架构方案设计，未部署）。

---

## 📚 目录

- [技术栈](#-技术栈)
- [环境要求](#-环境要求)
- [快速开始](#-快速开始)
- [测试账号](#-测试账号)
- [项目结构](#-项目结构)
- [API 接口文档](#-api-接口文档)
- [特色功能亮点](#-特色功能亮点)
- [MinIO 图片存储](#-minio-图片存储) ⭐
- [AI 伙伴配置](#-ai-伙伴配置) ⭐
- [数据库表结构](#-数据库表结构)
- [生产部署](#-生产部署)
- [常见问题](#-常见问题)
- [更新日志](#-更新日志)

---

## 🛠 技术栈

### 后端

| 技术 | 版本 | 说明 |
|---|---|---|
| Java | 17 | LTS 长期支持版 |
| Spring Boot | 3.3.x | 核心框架 |
| MyBatis-Plus | 3.5.7 | ORM 框架，自动 CRUD、分页插件 |
| Sa-Token | 1.38.0 | 登录认证，**Redis 持久化存储**（sa-token-redis-jackson） |
| MySQL | 8.0.x | 关系型数据库，复合覆盖索引优化查询 |
| Redis | 7+ | 缓存热点数据 + Sa-Token Session + 限流计数器 |
| WebSocket | - | 实时消息推送通道 |
| Resilience4j | 2.2.0 | **熔断器**（失败率≥50%触发，20秒半开） + **重试**（最多2次） |
| Spring AOP | - | 支撑 Resilience4j 注解切面 |
| SpringDoc OpenAPI | 2.6.0 | Swagger 接口文档 |
| HikariCP | - | Spring Boot 自带连接池，`maximum-pool-size=50` 高并发优化 |
| **MinIO Java SDK** | **8.5.12** | **对象存储：图片上传 / 桶初始化 / 公开读策略** |

### 前端

| 技术 | 版本 | 说明 |
|---|---|---|
| Vue | 3.5.x | `<script setup>` 组合式 API |
| Vite | 8.x | 构建工具（冷启动毫秒级），**allowedHosts=true** 支持 ngrok / Tunnel |
| Element Plus | 2.14+ | UI 组件库，浅色校园风统一配色 |
| **markdown-it** | **15.x** | **AI 伙伴回复的 Markdown 富文本渲染** |
| Pinia | 4.x | 全局状态管理（用户信息 / Token） |
| Axios | - | HTTP 请求封装（带 Token 拦截器 + 401 重定向） |
| Vue Router | 4.x | 路由管理（含登录守卫） |
| Sass | - | CSS 变量主题 / 气泡样式，响应式 4 级断点 |

### AI 服务（make-friends-ai）

| 技术 | 说明 |
|---|---|
| Flask | AI 微服务，默认端口 **5001**（本机 5000 被占用时改端口） |
| Ollama | 本地大模型 `qwen3.8:27b`，OpenAI 兼容接口 `http://127.0.0.1:11434` |
| LLM Provider | 可切换 `ollama`（本地）/ `deepseek`（云端备用），封装于 `services/llm_service.py` |
| 角色化对话 | 自定义人设 + 系统 prompt 排版指引，支持 SSE 流式输出 |

---

## 📦 环境要求

| 软件 | 最低版本 | 验证命令 | 下载 |
|---|---|---|---|
| JDK | 17 | `java -version` | https://adoptium.net/zh-CN/temurin/releases/ |
| Maven | 3.9 | `mvn -v` | https://maven.apache.org/download.cgi |
| Node.js | 20 | `node -v` / `npm -v` | https://nodejs.org/ |
| MySQL | 8.0 | `Get-Service MySQL*` | https://dev.mysql.com/downloads/installer/ |
| Redis | 7.0 | `redis-cli ping` | Windows: https://github.com/tporadowski/redis/releases |
| MinIO | 最新版 | `http://localhost:9000/minio/health/live` | 对象存储，桶 `make-friends`（详见 [MinIO 图片存储](#-minio-图片存储)） |
| Ollama (可选) | 最新版 | `ollama list` | AI 伙伴本地模型 `qwen3.8:27b` |
| Python (可选) | 3.10+ | `python --version` | 运行 Flask AI 服务 |
| cloudflared (可选) | 最新版 | `cloudflared --version` | 用于公网穿透 https://github.com/cloudflare/cloudflared/releases |

**Maven 阿里云镜像加速**：编辑 `conf/settings.xml` 的 `<mirrors>`：

```xml
<mirror>
    <id>aliyunmaven</id>
    <mirrorOf>*</mirrorOf>
    <name>阿里云公共仓库</name>
    <url>https://maven.aliyun.com/repository/public</url>
</mirror>
```

**npm 国内镜像**：`npm config set registry https://registry.npmmirror.com`

---

## 🚀 快速开始

### 1. 数据库初始化

```sql
CREATE DATABASE IF NOT EXISTS make_friends
    DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_general_ci;
USE make_friends;
```

命令行导入 SQL（顺序不能反）：

```powershell
mysql -u root -p make_friends < make-friends-backend/sql/makefriends_schema.sql
mysql -u root -p make_friends < make-friends-backend/sql/004_db_indexes.sql
mysql -u root -p make_friends < make-friends-backend/sql/003_hobby_occupation_dict.sql
mysql -u root -p make_friends < make-friends-backend/sql/005_seed_test_users.sql
```

### 2. 检查 Redis 与 MinIO 是否启动

```powershell
redis-cli ping
# 返回 PONG 说明正常

# MinIO（Docker 方式）
docker run -d --name minio -p 9000:9000 -p 9001:9001 `
  -e "MINIO_ROOT_USER=admin" -e "MINIO_ROOT_PASSWORD=你的密码" `
  minio/minio server /data --console-address ":9001"
# 浏览器打开 http://localhost:9001 创建桶 make-friends
```

### 3. 修改后端配置

编辑 `make-friends-backend/src/main/resources/application.yml`：

```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/make_friends?useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
    username: root
    password: 你自己的 MySQL root 密码    # ← 修改这里
  data:
    redis:
      host: 127.0.0.1
      port: 6379
      # password: 你的Redis密码（没有就留空）

file:
  upload:
    path: ${user.dir}/uploads/          # MinIO 失败时的本地回退目录
    url-prefix: /api/files/

minio:
  endpoint: http://localhost:9000      # S3 API 端口（Console 是 9001）
  access-key: admin
  secret-key: ${MINIO_SECRET_KEY:你的密码}   # ← 推荐用环境变量，避免把密钥写进仓库
  bucket: make-friends
  public-url: http://localhost:9000/make-friends   # ← 部署时改成实际域名
  enabled: true
```

> 后端启动时会自动检查桶是否存在，并设置为**公开读策略**（`s3:GetObject`），使 `<img>` 可直接匿名加载。
> 重启后端前请设置环境变量 `MINIO_SECRET_KEY` 为你的 MinIO 密钥；未设置时使用占位值，上传接口会自动回退本地磁盘。

### 4. 启动后端

```powershell
# 可选：配置本机 JDK / Maven 路径
$env:JAVA_HOME = "D:\JDK"
$env:MAVEN_HOME = "D:\apache-maven-3.9.14"
$env:PATH = "$env:JAVA_HOME\bin;$env:MAVEN_HOME\bin;$env:PATH"

cd make-friends-backend
mvn spring-boot:run
```

✅ 成功标志：控制台出现 `Started MakeFriendsApplication`

### 5. 启动 AI 服务（可选，AI 伙伴功能需要）

```powershell
cd make-friends-ai
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
cp .env.example .env       # 按需改 PORT / OLLAMA_MODEL / LLM_PROVIDER
.\.venv\Scripts\python.exe app.py
```

本机 5000 端口常被占用，`.env` 里 `PORT=5001`；前端用 `vite.local.config.js` 把 `/ai-chat-api` 代理到 5001。

### 6. 启动前端（新开一个 PowerShell）

```powershell
cd make-friends-frontend
npm install      # 仅首次需要
npm run dev
# 若需覆盖本机端口（AI 服务 5001 / 后端 8080）：
npx vite --config vite.local.config.js --host 127.0.0.1
```

✅ 成功标志：终端打印 `➜  Local:   http://localhost:5173/`

### 7. 访问网站 → http://localhost:5173/

服务端口一览：前端 `5173` / 后端 `8080` / AI 服务 `5001` / Ollama `11434` / MinIO API `9000`、Console `9001` / MySQL `3306` / Redis `6379`。

---

## 🧪 测试账号

**演示密码统一为 `Test123456`**（公开仓库文档使用占位密码；本地演示环境请以种子 SQL 注释或你注册时设置的密码为准，见 `make-friends-backend/sql/005_seed_test_users.sql`）：

| 手机号 | 昵称 | 城市 | 备注 |
|---|---|---|---|
| 13800000001 | 林知夏 | 武汉 | 主要测试账号，有动态 & 评论 |
| 13800000002 | 陈默 | 北京 | |
| 13800000003 | 苏念 | 上海 | |
| 13800000004 | 顾言 | 上海 | |
| 13800000005 | 唐果 | 广州 | |
| 13800000006 | 周野 | 深圳 | |
| 13800000007 | 沈书瑶 | 杭州 | |
| 13800000008 | 李川 | 成都 | |
| 13800000009 | 许清 | 南京 | |
| 13800000010 | 江临 | 西安 | |
| 17603848360 | RokBJ | 杭州 | 项目作者账号，数据已重点补齐 |

---

## 🗂 项目结构

```
make-friends/
├── README.md                              # ⭐ 本文件
├── .gitignore
│
├── deploy/                                # ⭐ 部署文档 + 一键脚本（必看！）
│   ├── DEPLOY_LOCAL_WINDOWS.md            # 本地电脑 + Cloudflare Tunnel 完整部署手册
│   ├── start-all.ps1                      # ✨ 一键启动所有服务
│   ├── stop-all.ps1                       # ✨ 一键停止所有服务
│   ├── status-all.ps1                     # ✨ 查看所有服务状态
│   ├── nginx.conf                         # Nginx Windows 版配置（复制到 D:\nginx\conf\）
│   ├── cloudflared-config.yml             # Cloudflare Tunnel 配置模板
│   ├── application-prod.yml               # 后端生产环境配置示例
│   ├── DEPLOY_GUIDE_CLOUD.md              # 阿里云 Linux 服务器方案（备选）
│   └── DEPLOY_GUIDE_WINDOWS.md            # 阿里云 Windows Server 方案（备选）
│
├── make-friends-backend/                  # ☕ Spring Boot 后端
│   ├── README.md                          # 后端专用文档
│   ├── pom.xml                            # 含 minio 8.5.12
│   ├── sql/                               # 表结构 + 索引 + 字典 + 测试用户
│   │   ├── makefriends_schema.sql
│   │   ├── 004_db_indexes.sql
│   │   ├── 003_hobby_occupation_dict.sql
│   │   └── 005_seed_test_users.sql
│   └── src/main/
│       ├── java/com/makefriends/
│       │   ├── MakeFriendsApplication.java
│       │   ├── common/                    # Result / 全局异常 / Redis缓存 / 限流 / 熔断异常
│       │   ├── config/                    # MP / Sa-Token / CORS / WebSocket / 限流拦截器
│       │   │   └── MinioConfig.java       # ⭐ MinIO 客户端 + 桶初始化 + 公开读策略
│       │   ├── controller/                # 10 个 Controller（UploadController 写 MinIO）
│       │   ├── service/ + impl/           # 带 @CircuitBreaker @Retry 熔断重试注解
│       │   ├── mapper/ / entity/ / dto/ / vo/ / util/
│       │   └── websocket/                 # ChatWebSocketHandler (ConcurrentHashMap 线程安全)
│       └── resources/application.yml      # 含 minio.* 配置段
│
├── make-friends-ai/                       # 🤖 Flask AI 微服务（AI 伙伴 / 灵魂匹配）
│   ├── app.py                             # 端口 5001（.env PORT）
│   ├── .env.example                       # LLM_PROVIDER / OLLAMA_* / DEEPSEEK_*
│   ├── services/
│   │   ├── llm_service.py                 # Ollama / DeepSeek provider 封装
│   │   └── ai_chat_service.py             # 角色化对话 + Markdown 排版指引 + SSE 流式
│   └── utils/                             # 用户认证（Sa-Token Redis）
│
└── make-friends-frontend/                 # 💚 Vue 3 前端
    ├── README.md
    ├── package.json                       # 含 markdown-it
    ├── vite.config.js                     # Vite + allowedHosts=true + /api 代理到 8080
    ├── vite.local.config.js               # 本地覆盖：AI 代理指向 5001
    └── src/
        ├── App.vue                        # ⭐ 全局「晨雾极光」动态背景
        ├── api/                           # auth / user / match / dynamic / chat / upload / ai-chat
        ├── components/                    # UserCard / DynamicCard / CommentItem
        ├── layouts/MainLayout.vue         # 浅色校园风导航栏
        ├── router/ + stores/user.js
        ├── utils/format.js                # resolveAvatar / resolveImage（MinIO 地址直出）
        └── views/
            ├── auth/ (login / register / complete-profile)
            ├── ai/AiChatView.vue          # ⭐ AI 伙伴 + Markdown 富文本渲染
            ├── home/ (Hero 右侧当前用户头像 + 渐变光晕)
            ├── user/ (profile + edit + detail + match-list)
            ├── dynamic/ (square 瀑布流 / publish / 沉浸式 detail)
            ├── chat/ (session-list + chat-room 含关系档案侧栏)
            └── match/
```

---

## 📡 API 接口文档

启动后端后访问 Swagger UI：**http://localhost:8080/api/swagger-ui.html**

| 模块 | 接口（统一前缀 `/api`） | 说明 | 鉴权 |
|---|---|---|---|
| 🔐 Auth | POST /auth/register · POST /auth/login · POST /auth/logout | 登录注册；**第3次错误开始计数→5次锁10分钟** | ❌/❌/✅ |
| 👤 User | GET /user/me · PUT /user/me · GET /user/{id} · GET /user/list | 用户资料（敏感字段 phone/password/status 禁止修改） | ✅ |
| 💘 Match | POST /match/like/{uid} · DELETE /match/unlike/{uid} · GET /match/status/{uid} · GET /match/my-likes · /who-likes-me · /mutual · /tacit/{uid} | 喜欢/互关/三维默契度 | ✅ |
| 📝 Dynamic | POST /dynamic · DELETE /{id} · GET /list · GET /{id} · GET /user/{uid} · GET /my | 动态 CRUD（@CircuitBreaker + @Retry） | ✅ |
| 💬 Comment | POST /comment · DELETE /{id} · GET /list/{dynamicId} | 二级评论（findRootId统一挂根节点） | ✅ |
| 👍 Like | POST /like/toggle/{did} · GET /check/{did} | 点赞去重 | ✅ |
| 💬 Chat | GET /sessions · GET /messages/{sid}?page=&pageSize= · POST /send · PUT /read/{sid} · GET /unread-count · DELETE /session/{sid} | 聊天+分页消息（20条/页，@Transactional + 熔断） | ✅ |
| 📤 Upload | POST /upload/image | 图片上传（**写入 MinIO `images/`**，返回 MinIO 公开 URL；失败回退本地 `/api/files/`） | ✅ |
| 🤖 AI 伙伴 | GET /ai/character · GET /ai/chat/messages · POST /ai/chat/send · POST /ai/chat/stream | Flask AI 服务（端口 5001，前端经 `/ai-chat-api` 代理），角色人设 + Markdown 回复 | ✅ |

- **IP 限流**：单 IP 每分钟 180 次上限（Redis `incrEx` 分桶计数），超限返回 429 Too Many Requests
- **熔断降级**：关键写操作失败率≥50%→熔断，20s后半开试探；失败最多重试 2 次
- **WebSocket 推送**：`ws://localhost:8080/api/ws/chat?satoken=xxx`

---

## 💎 特色功能亮点

### ⭐① 默契匹配度（三维实时算法）

| 维度 | 权重 | 算法 |
|------|------|------|
| 🧠 性格契合 | 40% | 基础 72 分 + 消息互动加成(≤15) + 共同爱好加成(≤13) |
| 🎨 兴趣相似 | 35% | Jaccard 相似度 |
| 💬 聊天频率 | 25% | 基于消息条数的非线性映射 |

环形中心表情和文字动态变化：≥90💘超合拍 / ≥75💕很契合 / ≥60✨聊得来 / ≥40🌸多交流 / <40🌱慢慢来

### ⭐② 三层防护架构（高并发必备）

```
用户请求
   │
   ▼
Layer ③ [限流 / 登录锁] GlobalRateLimitFilter (order=0, 最高优先级)
     ├─ IP级 180次/分钟 (Redis分桶)
     └─ 登录失败 5次/60秒 → 锁定10分钟
   │
   ▼
Layer ② [数据库层保护]
     ├─ HikariCP 50连接池
     ├─ MySQL 5张表复合覆盖索引
     └─ Resilience4j @CircuitBreaker(失败率≥50%) + @Retry(最多2次)
   │
   ▼
Layer ① [Redis 缓存] Cache-Aside Pattern
     ├─ Sa-Token token 持久化到 Redis (sa-token.type=redis)
     ├─ 用户详情/字典数据缓存
     └─ 限流计数器 Redis.incrEx
```

### ⭐③ 聊天室（7主题+表情包+懒加载）

- **主题皮肤**：樱花粉 / 薄荷绿 / 天空蓝 / 星夜紫 / 暖阳橙 / 奶咖色 / 极简白。CSS 变量 + localStorage 持久化。面板 `<Teleport to="body">` 避免截断
- **分类表情包**：7 个分类 × 近 200 emoji + 最近使用 24 条。`textarea.selectionStart` 精确光标插入
- **懒加载分页**：首屏 20 条，上滑触顶 prepend 前 20 条，记录 oldHeight 保持滚动位置稳定。顶部提示三态（上滑/加载/已到顶）
- **右键菜单**：复制 / 转发 / 撤回（2分钟内，自己发的）。气泡消息用 `<Teleport to="body">` 渲染，避免 `.glass-card` 元素 `backdrop-filter` 创建新包含块导致 fixed 定位异常

### ⭐④ 全站视觉：浅色校园风 +「晨雾极光」动态背景

- **统一色板**：`#4C6FFF`（主蓝）/ `#FF7A9A`（点缀粉）/ `#7C6EF0`（辅紫），全站配色与布局协调统一
- **动态背景**：冷白薄雾底 + 5 团有机形状光晕（蓝/紫/粉/青，缓慢呼吸流动）+ 3 道丝绸光带 + 分三层大小的星尘光点 + 细腻点阵 + 颗粒噪点；全部低频 `transform`/`opacity` 动画
- **认证页统一**：登录 / 注册 / 资料完善页去掉各自不透明背景，透出全局动态背景；卡片玻璃质感与背景呼应
- **尊重系统偏好**：`prefers-reduced-motion: reduce` 时自动关闭全部背景动画

### ⭐⑤ MinIO 图片对象存储（详见 [专章](#-minio-图片存储)）

- 动态配图、用户头像、新上传图片统一存 MinIO；桶公开读，`<img>` 匿名直连
- 后端 `MinioConfig` 启动即确保桶存在并设置 `s3:GetObject` 公开策略
- 加载从国外图床的 15s 超时降到 **约 9ms**

### ⭐⑥ AI 伙伴（Markdown 富文本排版）

- 本地 Ollama `qwen3.8:27b`，无需云端 API Key；Flask 服务封装 provider，可切换 DeepSeek 云端备用
- 前端 `markdown-it` 渲染：标题（蓝色左边框）、有序/无序列表、引用块（紫色渐变底）、行内代码 / 深色代码块、分割线、表格、链接
- 后端系统 prompt 内置排版指引，对数据库旧角色动态追加，长回复自动结构化；日常闲聊保持自然
- 安全：禁止原始 HTML、链接自动加 `noopener noreferrer`；用户消息保持纯文本

### ⭐⑦ 动态广场与沉浸式详情

- **瀑布流**：按容器宽度 1/2 列自适应，`columns` 计算属性把列表按索引取模分列，解决 Grid 同行等高留白
- **渐变骨架屏**：图片加载前显示蓝紫粉渐变骨架，避免白块闪烁
- **沉浸式详情页**：左侧 sticky 深色媒体舞台（模糊氛围背景 + 主图 + 左右箭头 + 缩略图 + 计数），右侧信息面板承载作者 / 正文 / 互动 / 评论

### ⭐⑧ 消息页「TA 的档案」关系侧栏

5 个层次分明的模块：沉浸式资料卡（渐变封面 + 悬浮呼吸头像 + 真实签名 + 相识天数/消息数/匹配日期）→ 默契度卡（环形 + 分数 + 性格/兴趣/聊天三维条）→ 共同点卡（双方爱好交集优先）→ 聊天记忆卡（关系阶段标签）→ 聊天灵感卡（基于对方兴趣动态生成 3 条开场白，点击填入输入框）。全部样式走主题变量，7 套聊天主题通用。

### ⭐⑨ 本地秒变公网 🌍

Cloudflare Tunnel + Nginx + 一键 PowerShell 脚本，5 分钟把本地网站发布到 **https://rokbj.me**，免费 HTTPS、全球 CDN、无需公网 IP、无需路由器配置。详见 `deploy/DEPLOY_LOCAL_WINDOWS.md`。

---

## 🖼 MinIO 图片存储

项目早期动态配图使用 `picsum.photos`（国外图床），国内访问经常 15 秒超时甚至失败，是「图片加载很慢」的根本原因。现已把**所有图片**迁移到自建 MinIO。

### 架构

```
浏览器 <img>  ──匿名直读──>  MinIO :9000 / make-friends
                              ├── dynamics/<seed>.webp   动态配图
                              ├── avatars/<name>.webp    用户头像
                              └── images/<uuid>.<ext>    新上传图片
MySQL 只存 MinIO 公开 URL；后端 UploadController 负责写入
```

### 配置

`make-friends-backend/src/main/resources/application.yml`：

```yaml
minio:
  endpoint: http://localhost:9000       # S3 API
  access-key: admin
  secret-key: ${MINIO_SECRET_KEY:你的密码}   # 推荐用环境变量
  bucket: make-friends
  public-url: http://localhost:9000/make-friends
  enabled: true
```

启动后端时 `MinioConfig` 会自动：检查桶是否存在 → 不存在则创建 → 设置公开读策略。重启前设置环境变量 `MINIO_SECRET_KEY` 为本机密钥。

### 桶策略

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"AWS": "*"},
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::make-friends/*"
  }]
}
```

### 上传接口

`POST /api/upload/image` 优先写 MinIO 的 `images/` 目录，返回 MinIO 公开 URL 与 `storage: "minio"`；MinIO 不可用时自动回退本地磁盘并返回 `storage: "local"`（兼容旧逻辑）。

### 部署到公网时

`minio.public-url` 与数据库中已存的图片 URL 都含 `localhost:9000`，换服务器/域名后需要一并替换：

```sql
UPDATE user_dynamics
SET images = REPLACE(images, 'http://localhost:9000/make-friends', 'https://你的域名/make-friends');
UPDATE users
SET avatar = REPLACE(avatar, 'http://localhost:9000/make-friends', 'https://你的域名/make-friends');
```

> 性能对比：picsum 15s 超时/失败 → MinIO 平均 **9ms**（20/20 抽检可达）。

---

## 🤖 AI 伙伴配置

AI 伙伴是 Flask 微服务（`make-friends-ai/`），前端经 `/ai-chat-api` 代理访问。

### 1. 准备模型

```powershell
ollama pull qwen3.8:27b
ollama list        # 确认模型存在
```

### 2. 配置 `.env`

```ini
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3.8:27b
OLLAMA_TIMEOUT=300
PORT=5001            # 本机 5000 常被占用
```

云端备用：把 `LLM_PROVIDER` 改为 `deepseek` 并填 `DEEPSEEK_API_KEY`。

### 3. 启动并验证

```powershell
cd make-friends-ai
.\.venv\Scripts\python.exe app.py
curl http://127.0.0.1:5001/health
```

前端本地开发用 `npx vite --config vite.local.config.js --host 127.0.0.1` 把 `/ai-chat-api` 代理到 5001。

### 4. Markdown 排版

后端 `services/ai_chat_service.py` 的 `_FORMAT_GUIDE` 引导模型用标题 / 列表 / 加粗 / 引用组织内容；前端 `AiChatView.vue` 用 `markdown-it` 渲染 `.md-body` 样式。数据库里已存在的旧角色会在调用 LLM 时动态追加排版要求，无需重建角色。

---

## 🗄 数据库表结构

完整 DDL：`make-friends-backend/sql/makefriends_schema.sql` + `004_db_indexes.sql`（通过 MySQL `SHOW CREATE TABLE` 真实导出）

| 表名 | 说明 | 核心索引 |
|---|---|---|
| users | 用户表 | `uk_users_phone` 手机号唯一；online_status + last_active_at 在线判定 |
| user_matches | 匹配关系 | user_id, target_user_id, match_type (1=喜欢 / 2=取消 / 3=互关) |
| chat_sessions | 会话 | user1_id / user2_id（min/max 生成规则）；user1_deleted / user2_deleted 双删除标记；**idx_session_created** (session_id, created_at DESC) |
| chat_messages | 聊天消息 | session_id, sender_id, receiver_id, msg_type(1=text/2=image), is_read, is_withdrawn；**idx_session_receiver_read** 三列复合索引 |
| user_dynamics | 动态 | user_id, content, images, like_count, comment_count, status；**idx_user_created / idx_status_created / idx_dynamic_created** 三个复合索引 |
| dynamic_comments | 评论 | dynamic_id, user_id, content, parent_id, reply_to_user_id；仅两层（parent_id / root_id 追溯展平） |
| dynamic_likes | 点赞 | uk_dynamic_user 唯一索引防重复 |
| hobby_dict | 爱好字典 | 180+ 条，name + category，100+ 常用爱好配专属 emoji |
| occupation_dict | 职业字典 | 200+ 条，name + category |

---

## ☁️ 生产部署

### 👉 方案 A：本地电脑 + Cloudflare Tunnel（免费，适合开发/小流量）⭐ 当前线上

完整步骤 + 一键脚本详见 `deploy/DEPLOY_LOCAL_WINDOWS.md`。

**日常使用（管理员 PowerShell）**：

```powershell
cd E:\TraePorject\make-friends\deploy

.\start-all.ps1    # 一键启动: Redis→MySQL→后端→Nginx→Cloudflare Tunnel
.\status-all.ps1   # 一键检查: 进程/端口/HTTP/文件 全维度
.\stop-all.ps1     # 一键停止
```

访问 **https://rokbj.me** 即可。

### 👉 方案 B：阿里云服务器（正式运营）

Linux 版见 `deploy/DEPLOY_GUIDE_CLOUD.md`；
Windows Server 版见 `deploy/DEPLOY_GUIDE_WINDOWS.md`。

### 打包命令

```powershell
# 后端
cd make-friends-backend
D:\apache-maven-3.9.14\bin\mvn.cmd clean package -DskipTests
# → target/make-friends-backend-1.0.0.jar

# 前端
cd ..\make-friends-frontend
npm run build
# → dist/（交给 Nginx root）
```

---

## ❓ 常见问题

### Q1: 后端启动 "Communications link failure"

→ 检查 MySQL 服务是否启动 + `application.yml` 密码是否正确 + 3306 端口是否在监听。

### Q2: 后端启动 "Address already in use"

→ `netstat -ano | findstr :8080` → `taskkill /PID <PID> /F`，或改 `server.port`。

### Q3: 前端接口 401 / Network Error

→ 先访问 http://localhost:8080/api/actuator/health 确认后端 UP → 清 localStorage → 重新登录 → 查 `vite.config.js` 的 proxy target。

### Q4: 前端 Module not found

→ 删 `node_modules` 重新 `npm install`。

### Q5: 图片加载很慢 / 显示不出来

→ 现在图片走 MinIO：先确认 `http://localhost:9000/make-friends/dynamics/<seed>.webp` 能匿名返回 200；若 403，检查桶公开读策略（`MinioConfig` 启动时会自动设置）。若数据库仍是 `picsum.photos` 地址，那是旧数据，按 [MinIO 图片存储](#-minio-图片存储) 迁移。

### Q5b: 上传图片刷新 404

→ 若返回值 `storage: "minio"`，检查 MinIO 桶与 `minio.public-url`；若 `storage: "local"`（回退），检查 `file.upload.path` 是否为启动机器真实绝对路径，以及 `WebConfig` 是否放行 `/api/files/**`。

### Q5c: AI 伙伴不回复 / 5001 连不上

→ 依次检查 Ollama（`ollama list`）、AI 服务（`.env` 的 `PORT` 与 `LLM_PROVIDER`）、前端代理（`vite.local.config.js` 的 `/ai-chat-api` target）。

### Q6: 聊天 WebSocket 连接失败

→ Nginx 必须加 `Upgrade` + `Connection upgrade` 头 + `proxy_read_timeout 86400s`。见 `deploy/nginx.conf`。

### Q7: 外网 rokbj.me 打不开 / 502

→ 先跑 `deploy/status-all.ps1` 看服务状态 → 再检查 `cloudflared tunnel run rokbj` 窗口是否有 `Connection registered`。**Tunnel 窗口不能关！**

---

## 📝 更新日志

### 2026-12-21 · 图片存储 MinIO 化 + 文档全面更新

- **MinIO 对象存储**：新增 `MinioConfig` + `minio` 8.5.12 依赖；`UploadController` 改为写 MinIO（失败回退本地）；桶自动创建并设公开读策略
- **图片迁移**：动态配图与用户头像全部迁到 MinIO，数据库 picsum 地址清零；加载从 15s 超时降到约 9ms
- **README 全面更新**：补充 MinIO / AI 伙伴专章、真实测试账号、项目结构、常见问题与部署注意事项

### 近期功能迭代

- **AI 伙伴 Markdown 排版**：`markdown-it` 富文本渲染 + 后端 prompt 排版指引（含旧角色动态追加）
- **全局动态背景**：「晨雾极光」有机光晕 / 丝绸光带 / 星尘光点 / 点阵 / 噪点，认证页透出背景，适配 `prefers-reduced-motion`
- **消息页关系侧栏**：「TA 的档案」5 模块（资料 / 默契度 / 共同点 / 聊天记忆 / 聊天灵感）
- **动态广场**：瀑布流布局 + 渐变骨架屏；**动态详情**：沉浸式双栏 sticky 媒体舞台
- **首页与全站视觉**：浅色校园风统一色板、用户卡片与首页重排
- **AI 配置**：接入本地 Ollama `qwen3.8:27b`（Flask AI 服务，端口 5001）
- **移除**：视频通话 / 数字人实时对话相关代码与 AutoDL 部署脚本（保留架构方案文档）
- **数据**：生成聊天记录、匹配、动态、评论、点赞等业务测试数据；中文昵称 + RokBJ 资料/数据补齐
- **宣传片**：30 秒 Meecture 宣传视频

---

## 📝 许可证

本项目仅供**学习交流**使用，请勿用于商业用途。

