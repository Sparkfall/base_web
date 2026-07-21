# Vue 3 基础模板工程

> 一个可迁移、可复用的 Vue 3 + TypeScript 企业级项目模板规范集合
> 
> 涵盖项目结构、API 层、数据持久化、代码文档化等完整开发规范

---

## 📚 文档导航

本文档库包含三个层次的内容：

| 层次           | 目录             | 内容说明               |
| ------------ | -------------- | ------------------ |
| **参考链接**     | `reference.md` | Vue 生态系统官方文档链接汇总   |
| **原始资料**     | `raw/`         | 网络收集的最佳实践原始资料      |
| **Skill 规范** | `skills/`      | 可直接使用的标准化 Skill 文档 |
| **工作流**      | `workflow.md`  | 本项目的完整创建工作流程       |

---

## 🚀 快速开始

### 1. 查看官方文档参考

```bash
cat reference.md
```

包含 Vue 3、Vue Router、Pinia、Vite、Vitest 等官方文档链接。

### 2. 阅读详细规范

| 规范主题    | 原始资料                                      | Skill 文档                                 |
| ------- | ----------------------------------------- | ---------------------------------------- |
| 项目结构    | `raw/project-structure-best-practices.md` | `skills/vue-project-structure/SKILL.md`  |
| API 层封装 | `raw/api-layer-best-practices.md`         | `skills/vue-api-layer/SKILL.md`          |
| 数据持久化   | `raw/data-persistence-best-practices.md`  | `skills/vue-data-persistence/SKILL.md`   |
| 代码注释    | `raw/jsdoc-comment-conventions.md`        | `skills/vue-code-documentation/SKILL.md` |

### 3. 复用工作流程

查看 `workflow.md` 了解如何基于本工作流创建新的模板工程。

---

## 📁 项目结构

```
base_vue/
├── README.md                          # 本文件 - 项目入口文档
├── reference.md                       # 官方文档参考链接
├── workflow.md                        # 完整创建工作流程
│
├── raw/                               # 原始收集资料
│   ├── project-structure-best-practices.md
│   ├── api-layer-best-practices.md
│   ├── data-persistence-best-practices.md
│   └── jsdoc-comment-conventions.md
│
└── skills/                            # Skill 规范文档
    ├── vue-project-structure/
    │   └── SKILL.md                   # 项目结构规范
    ├── vue-api-layer/
    │   └── SKILL.md                   # API 层封装规范
    ├── vue-data-persistence/
    │   └── SKILL.md                   # 数据持久化规范
    └── vue-code-documentation/
        └── SKILL.md                   # 代码注释规范
```

---

## 🎯 Skill 文档详解

### 1. vue-project-structure

**用途**：项目目录结构、命名规范、文件组织

**适用场景**：

- 新项目初始化
- 重构项目结构
- 制定团队规范

**核心内容**：

- 三种规模项目结构（小型/中大型/企业级）
- 组件命名规范（Base/App/The/领域前缀）
- 路径别名配置
- Composables vs Utils 区分

**快速参考**：

```
src/
├── api/modules/        # API 按业务领域划分
├── components/
│   ├── base/           # UI 基础组件
│   └── business/       # 业务组件
├── composables/        # 响应式逻辑
├── stores/modules/     # Pinia 状态管理
├── types/              # 全局类型
├── utils/              # 纯工具函数
└── views/              # 页面视图
```

---

### 2. vue-api-layer

**用途**：Axios 封装、API 层设计、请求管理

**适用场景**：

- 设计 API 层架构
- 统一请求/响应处理
- 错误处理规范

**核心内容**：

- Axios 实例配置
- 请求/响应拦截器
- 业务模块封装
- TypeScript 类型支持
- 请求取消与重试机制

**快速参考**：

```typescript
// api/modules/user.ts
export const userApi = {
  login: (data: LoginParams) => 
    post<LoginResult>('/auth/login', data),
  getUserInfo: () => 
    get<UserInfo>('/user/info'),
}

// 组件中使用
const { data, loading, execute } = useRequest(userApi.getUserInfo, {
  immediate: true
})
```

---

### 3. vue-data-persistence

**用途**：localStorage/sessionStorage 封装、Pinia 持久化

**适用场景**：

- 设计数据持久化方案
- 状态保存与恢复
- 跨标签页同步

**核心内容**：

- Storage 工具类封装
- useStorage/useSessionForm Composables
- Pinia 持久化插件配置
- 数据加密方案
- 安全最佳实践

**快速参考**：

```typescript
// 响应式存储
const isDark = useStorage('darkMode', false)

// Pinia 持久化
export const useAuthStore = defineStore('auth', () => {
  // ... store 定义
}, {
  persist: {
    paths: ['token', 'userInfo']
  }
})
```

---

### 4. vue-code-documentation

**用途**：JSDoc 注释规范、组件文档化

**适用场景**：

- 制定代码注释规范
- 生成项目文档
- 组件库文档化

**核心内容**：

- JSDoc 标签速查
- Props/Emits/Slots 文档化
- Composables 文档化
- 类和接口注释
- VS Code 代码片段

**快速参考**：

```typescript
/**
 * 用户认证 Composable
 * @description 提供登录/登出功能和认证状态
 * @example
 * ```vue
 * <script setup>
 * const { isLoggedIn, login, logout } = useAuth()
 * </script>
 * ```
 */
export function useAuth() {
  // ...
}
```

---

## 🛠️ 技术栈推荐

基于 2026 年最新实践，推荐以下技术栈：

| 类别     | 推荐工具                       | 版本     |
| ------ | -------------------------- | ------ |
| 框架     | Vue                        | 3.5.x  |
| 构建工具   | Vite                       | 8.x    |
| 路由     | Vue Router                 | 5.x    |
| 状态管理   | Pinia                      | 3.x    |
| 测试框架   | Vitest                     | 3.x    |
| E2E 测试 | Playwright                 | latest |
| 代码规范   | ESLint + Prettier + Oxlint | latest |

---

## 📖 使用指南

### 场景 1：新项目初始化

1. 阅读 `skills/vue-project-structure/SKILL.md`
2. 根据项目规模选择目录结构
3. 配置路径别名和 IDE
4. 按照规范创建初始文件

### 场景 2：API 层封装

1. 阅读 `skills/vue-api-layer/SKILL.md`
2. 创建 `api/index.ts` 配置 Axios 实例
3. 创建 `api/modules/` 业务模块
4. 配置拦截器处理认证和错误

### 场景 3：添加数据持久化

1. 阅读 `skills/vue-data-persistence/SKILL.md`
2. 创建 `utils/storage.ts` 封装工具
3. 创建 `composables/useStorage.ts`
4. 安装并配置 `pinia-plugin-persistedstate`

### 场景 4：制定注释规范

1. 阅读 `skills/vue-code-documentation/SKILL.md`
2. 配置 VS Code 代码片段
3. 在项目中应用 JSDoc 规范
4. 使用 TypeDoc 生成文档

---

## 🔄 基于本模板创建新项目

```bash
# 1. 克隆或复制模板
cp -r base_vue new-project
cd new-project

# 2. 根据实际需求调整
# - 修改技能文档中的配置项
# - 调整项目结构
# - 添加业务特定的规范

# 3. 初始化项目
npm create vue@latest .
# 根据 skills/ 中的规范配置项目
```

---

## 📚 参考资源

### 官方文档

| 资源         | 链接                        |
| ---------- | ------------------------- |
| Vue 3      | https://vuejs.org/        |
| Vue Router | https://router.vuejs.org/ |
| Pinia      | https://pinia.vuejs.org/  |
| Vite       | https://vite.dev/         |
| Vitest     | https://vitest.dev/       |

### 风格指南

- [Vue 风格指南](https://vuejs.org/style-guide/)
- [TypeScript 手册](https://www.typescriptlang.org/docs/)
- [Axios 文档](https://axios-http.com/)

---

## ✅ 检查清单

使用本模板工程时，请确认：

### 基础配置

- [ ] 项目结构符合规范
- [ ] 路径别名已配置
- [ ] TypeScript 严格模式启用
- [ ] ESLint + Prettier 配置完成

### API 层

- [ ] Axios 实例已封装
- [ ] 拦截器已配置
- [ ] 业务 API 模块已划分
- [ ] 错误处理已统一

### 状态管理

- [ ] Pinia 已配置
- [ ] Store 按业务领域拆分
- [ ] 持久化配置完成（如需要）

### 代码规范

- [ ] JSDoc 规范已应用
- [ ] 组件命名符合规范
- [ ] 文件头注释已添加

---

## 📝 更新日志

| 日期         | 版本    | 说明                  |
| ---------- | ----- | ------------------- |
| 2026-04-09 | 1.0.0 | 初始版本，包含 4 个核心 Skill |

---

## 🤝 贡献指南

如需改进本模板：

1. 更新原始资料（`raw/` 目录）
2. 同步修改 Skill 文档（`skills/` 目录）
3. 更新本 README.md
4. 记录变更到更新日志

---

*本文档库由 Claude Code 辅助创建，作为 Vue 3 项目开发的规范参考。*

*最后更新：2026-04-09*
