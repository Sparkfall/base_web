# Vue 开发文档及最佳实践参考

> 本文档收集了 Vue 框架生态系统的官方文档、最佳实践和工具链参考链接，用于基础模板工程的开发参考。
> 更新日期：2026年4月

---

## 一、Vue 核心文档

### 1.1 Vue 3 官方文档（推荐）

| 资源         | 链接                                        | 说明                      |
| ---------- | ----------------------------------------- | ----------------------- |
| **英文官方文档** | https://vuejs.org/                        | Vue 3 主文档，包含指南、API参考、示例 |
| **中文官方文档** | https://cn.vuejs.org/                     | 官方中文翻译，与英文文档同步          |
| **快速入门指南** | https://vuejs.org/guide/introduction.html | 新用户入门教程                 |
| **API 参考** | https://vuejs.org/api/                    | 完整的 API 文档              |
| **在线演练场**  | https://play.vuejs.org/                   | Vue SFC 在线编辑器           |

### 1.2 Vue 2 文档（历史参考）

| 资源             | 链接                              | 说明                    |
| -------------- | ------------------------------- | --------------------- |
| **Vue 2 文档**   | https://v2.vuejs.org/           | Vue 2 旧版本文档（已停止维护）    |
| **Vue 2 迁移指南** | https://v3-migration.vuejs.org/ | Vue 2 升级到 Vue 3 的迁移指南 |

### 1.3 Vue 风格指南

| 资源            | 链接                                                            | 说明         |
| ------------- | ------------------------------------------------------------- | ---------- |
| **风格指南首页**    | https://vuejs.org/style-guide/                                | 官方代码风格规范   |
| **优先级A：必要**   | https://vuejs.org/style-guide/rules-essential.html            | 防止错误的必要规则  |
| **优先级B：强烈推荐** | https://vuejs.org/style-guide/rules-strongly-recommended.html | 提升可读性的规则   |
| **优先级C：推荐**   | https://vuejs.org/style-guide/rules-recommended.html          | 保持一致性的规则   |
| **优先级D：谨慎使用** | https://vuejs.org/style-guide/rules-use-with-caution.html     | 特殊场景下的注意事项 |

---

## 二、路由与状态管理

### 2.1 Vue Router

| 资源             | 链接                               | 说明                |
| -------------- | -------------------------------- | ----------------- |
| **官方文档**       | https://router.vuejs.org/        | Vue Router 4 官方文档 |
| **GitHub 仓库**  | https://github.com/vuejs/router  | 源码和更新日志           |
| **DevDocs 镜像** | https://devdocs.io/vue_router~4/ | 离线文档和快速搜索         |

**注意**：Vue Router 5 已于 2026年1月发布，支持文件系统路由和增强的数据加载功能。

### 2.2 Pinia（官方推荐状态管理）

| 资源            | 链接                               | 说明         |
| ------------- | -------------------------------- | ---------- |
| **官方文档**      | https://pinia.vuejs.org/         | Pinia 官方文档 |
| **快速参考**      | https://pinia.vuejs.org/llms.txt | 快速参考文档     |
| **GitHub 仓库** | https://github.com/vuejs/pinia   | 源码仓库       |

**提示**：Pinia 是 Vue 官方推荐的状态管理库，已取代 Vuex。

### 2.3 Vuex（已停止维护）

| 资源            | 链接                            | 说明       |
| ------------- | ----------------------------- | -------- |
| **GitHub 仓库** | https://github.com/vuejs/vuex | 仅用于维护旧项目 |

---

## 三、构建工具

### 3.1 Vite（推荐）

| 资源              | 链接                                     | 说明                |
| --------------- | -------------------------------------- | ----------------- |
| **官方文档**        | https://vite.dev/guide/                | Vite 8 官方文档       |
| **Vite 8 发布公告** | https://vite.dev/blog/announcing-vite8 | 2026年3月发布的 Vite 8 |
| **配置参考**        | https://vitejs.dev/config/             | 完整的配置选项           |
| **插件仓库**        | https://registry.vite.dev              | 官方插件搜索目录          |
| **GitHub 仓库**   | https://github.com/vitejs/vite         | 源码和更新日志           |
| **在线演练**        | https://vite.new                       | 在线体验 Vite         |

**Vite 8 新特性**：

- 使用 Rolldown（Rust 编写）统一打包器，构建速度提升 10-30 倍
- 内置文件系统路由支持
- 实验性 DevTools

### 3.2 Vue CLI（旧项目）

| 资源       | 链接                     | 说明                       |
| -------- | ---------------------- | ------------------------ |
| **官方文档** | https://cli.vuejs.org/ | Vue CLI 文档（新项目建议使用 Vite） |

---

## 四、测试工具

### 4.1 Vue Test Utils

| 资源              | 链接                                  | 说明                       |
| --------------- | ----------------------------------- | ------------------------ |
| **官方文档（Vue 3）** | https://test-utils.vuejs.org/guide/ | Vue Test Utils v2 文档     |
| **官方文档（Vue 2）** | https://v1.test-utils.vuejs.org/    | Vue Test Utils v1 文档（旧版） |
| **GitHub 仓库**   | https://github.com/vuejs/test-utils | 源码仓库                     |

### 4.2 Vitest（推荐测试框架）

| 资源            | 链接                                   | 说明          |
| ------------- | ------------------------------------ | ----------- |
| **官方文档**      | https://vitest.dev/                  | Vitest 官方文档 |
| **GitHub 仓库** | https://github.com/vitest-dev/vitest | 源码仓库        |

**为什么使用 Vitest**：

- 与 Vite 共享配置和转换管道
- 比 Jest 快 3-28 倍
- 内存使用减少 58%
- Vue/Vite 团队维护

### 4.3 E2E 测试

| 资源             | 链接                      | 说明             |
| -------------- | ----------------------- | -------------- |
| **Playwright** | https://playwright.dev/ | 微软开源的 E2E 测试工具 |
| **Cypress**    | https://www.cypress.io/ | 流行的 E2E 测试框架   |

---

## 五、代码质量工具

### 5.1 ESLint

| 资源                | 链接                                                   | 说明                |
| ----------------- | ---------------------------------------------------- | ----------------- |
| **ESLint 插件 Vue** | https://eslint.vuejs.org/user-guide/                 | 官方 Vue ESLint 插件  |
| **Vue ESLint 配置** | https://www.npmjs.com/package/@vue/cli-plugin-eslint | Vue CLI ESLint 插件 |

### 5.2 类型检查

| 资源                    | 链接                                               | 说明                    |
| --------------------- | ------------------------------------------------ | --------------------- |
| **Vue TypeScript 指南** | https://vuejs.org/guide/typescript/overview.html | Vue + TypeScript 官方指南 |

---

## 六、生态系统

### 6.1 UI 组件库

| 资源                 | 链接                        | 说明                  |
| ------------------ | ------------------------- | ------------------- |
| **Element Plus**   | https://element-plus.org/ | 基于 Vue 3 的组件库       |
| **Ant Design Vue** | https://www.antdv.com/    | Ant Design 的 Vue 实现 |
| **Naive UI**       | https://www.naiveui.com/  | 图森未来开源的 Vue 3 组件库   |
| **Vuetify**        | https://vuetifyjs.com/    | Material Design 组件库 |
| **Quasar**         | https://quasar.dev/       | 跨平台开发框架             |

### 6.2 服务端渲染（SSR）

| 资源              | 链接                                | 说明            |
| --------------- | --------------------------------- | ------------- |
| **Nuxt 3**      | https://nuxt.com/                 | Vue 的 SSR 框架  |
| **Vite SSR 指南** | https://vitejs.dev/guide/ssr.html | Vite SSR 配置指南 |

### 6.3 开发工具

| 资源               | 链接                          | 说明         |
| ---------------- | --------------------------- | ---------- |
| **Vue DevTools** | https://devtools.vuejs.org/ | 浏览器开发者工具扩展 |

---

## 七、最佳实践参考

### 7.1 推荐架构

```
src/
├── api/               # API 接口封装
│   └── modules/       # 按模块划分
├── assets/            # 静态资源
├── components/        # 组件
│   ├── base/          # 基础 UI 组件
│   └── business/      # 业务组件
├── composables/       # 可复用逻辑（Composition 函数）
├── router/            # 路由配置
├── stores/            # Pinia 状态管理
│   └── modules/       # 按模块划分
├── types/             # TypeScript 类型定义
├── utils/             # 纯工具函数
└── views/             # 页面组件
```

### 7.2 命名规范

| 元素    | 约定                            | 示例                        |
| ----- | ----------------------------- | ------------------------- |
| 组件文件名 | PascalCase                    | `UserProfile.vue`         |
| 组件使用  | PascalCase                    | `<UserProfile />`         |
| 组合式函数 | camelCase 带 use 前缀            | `useAuth.ts`              |
| 事件名   | kebab-case                    | `$emit('user-login')`     |
| Props | camelCase（脚本）/ kebab-case（模板） | `userName` / `:user-name` |

### 7.3 2026 年技术栈推荐

| 类别         | 推荐工具                       |
| ---------- | -------------------------- |
| 构建工具       | Vite 8                     |
| 路由         | Vue Router 5               |
| 状态管理       | Pinia                      |
| 测试框架       | Vitest                     |
| E2E 测试     | Playwright                 |
| 代码规范       | ESLint + Prettier + Oxlint |
| TypeScript | 严格模式启用                     |

---

## 八、社区资源

| 资源              | 链接                                   | 说明             |
| --------------- | ------------------------------------ | -------------- |
| **Vue 论坛**      | https://forum.vuejs.org/             | 官方社区论坛         |
| **Vue Discord** | https://chat.vuejs.org/              | 官方 Discord 服务器 |
| **Awesome Vue** | https://github.com/vuejs/awesome-vue | Vue 资源精选列表     |
| **Vue GitHub**  | https://github.com/vuejs             | 官方 GitHub 组织   |

---

## 九、版本信息（2026年4月）

| 项目         | 最新版本  | 说明        |
| ---------- | ----- | --------- |
| Vue        | 3.5.x | 当前稳定版     |
| Vue Router | 5.0.x | 2026年1月发布 |
| Pinia      | 3.x   | 稳定版       |
| Vite       | 8.0.x | 2026年3月发布 |
| Vitest     | 3.x   | 稳定版       |

**Vue 2 状态**：已于 2023年12月31日 停止维护，新项目请使用 Vue 3。

---

*本文档由 Claude Code 收集整理，作为 Vue 基础模板工程的开发参考。*
