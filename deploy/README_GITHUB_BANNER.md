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
  <img alt="Cloudflare" src="https://img.shields.io/badge/Cloudflare-Tunnel-E57E22?logo=cloudflare"/>
  <img alt="Nginx" src="https://img.shields.io/badge/Nginx-Reverse%20Proxy-009639?logo=nginx&logoColor=white"/>
</p>

---

## 🌏 项目介绍 · Project Intro

**【中文】**「搭伴」是一个面向高校校园青年的现代化互动社区平台。基于 **Spring Boot 3 + Vue 3 + MySQL 8 + Redis** 构建，集 **默契匹配推荐、动态图文广场、二级评论互动、实时 WebSocket 聊天（7 套皮肤主题 + 表情包 + 懒加载）、资料编辑、用户筛选、图片上传** 于一体；并内置 **Redis 缓存 + 数据库连接池 + 复合索引 + Resilience4j 熔断限流重试 + IP 限流 + 登录失败锁定** 三层防护架构，配合 Cloudflare Tunnel + Nginx 可实现**本地电脑一键公网部署**。

**【English】** **DaBan (搭伴 / "Buddy-Match")** is a modern campus social & dating community platform for college students. Built with **Spring Boot 3 + Vue 3 + MySQL 8 + Redis**, it ships with: 3D chemistry matching algorithm, dynamics feed with 2-level comments, real-time WebSocket chat (7 themes / emoji panel / lazy-loaded history), profile editor, user filters, image uploads. It also has a **3-layer defense architecture** (Redis cache + HikariCP/Indexes + Resilience4j CB/RateLimit/Retry + IP throttle + login lock) and ships with **one-click Cloudflare Tunnel + Nginx deployment scripts** so you can expose your local PC to the public internet with zero cloud server cost.

> 🎯 **线上演示 Live Demo**：**[https://rokbj.me](https://rokbj.me)**
> 🧪 **测试账号**：`13800000001` / `123456`（共 10 个：0001~0010）
> 🛡 **三层防护**：稳定抗并发 · 防暴力破解 · 防数据库雪崩
> 📦 **本地即部署**：Cloudflare Tunnel + Nginx + PowerShell 一键启停（详见 `deploy/` 目录）

---

## ✨ 功能一览 · Features
