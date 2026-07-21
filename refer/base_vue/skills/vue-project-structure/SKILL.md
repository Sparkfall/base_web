---
name: vue-project-structure
description: Vue 3 项目结构与文件架构规范。当用户询问 Vue 项目目录结构、文件组织、命名规范、项目架构设计时触发使用。适用于新项目初始化、重构项目结构、制定团队规范场景。
---

# Vue 3 项目结构与文件架构规范

## 概述

本文档提供 Vue 3 项目的标准目录结构和文件组织规范，旨在提高代码可维护性、团队协作效率和项目可扩展性。

## 目录结构标准

### 小型项目（扁平结构）

适合：个人项目、小型应用、原型开发

```
src/
├── components/       # 所有组件扁平存放
├── composables/      # 可复用逻辑
├── views/            # 页面组件
├── router/           # 路由配置
├── stores/           # 状态管理
├── utils/            # 工具函数
├── assets/           # 静态资源
└── main.ts
```

### 中大型项目（模块化结构）- 推荐

适合：企业应用、团队协作项目

```
src/
├── api/                  # API 层
│   ├── modules/          # 按业务领域划分
│   │   ├── user.ts
│   │   ├── order.ts
│   │   └── product.ts
│   └── index.ts          # axios 实例配置
├── components/
│   ├── base/             # 基础 UI 组件
│   │   ├── BaseButton.vue
│   │   ├── BaseInput.vue
│   │   └── BaseModal.vue
│   └── business/         # 业务组件
│       ├── UserCard.vue
│       └── ProductList.vue
├── composables/          # 可复用逻辑
│   ├── useAuth.ts
│   ├── useRequest.ts
│   └── usePermission.ts
├── layouts/              # 布局组件
│   ├── DefaultLayout.vue
│   ├── AdminLayout.vue
│   └── AuthLayout.vue
├── router/
│   ├── modules/          # 路由模块
│   │   ├── user.ts
│   │   └── admin.ts
│   └── index.ts
├── stores/               # Pinia 状态管理
│   ├── modules/
│   │   ├── user.ts
│   │   └── app.ts
│   └── index.ts
├── types/                # 全局类型定义
│   ├── user.ts
│   ├── api.ts
│   └── global.ts
├── utils/                # 纯工具函数
│   ├── formatDate.ts
│   ├── validators.ts
│   └── storage.ts
├── views/                # 页面视图
│   ├── home/
│   ├── user/
│   ├── product/
│   └── admin/
└── main.ts
```

### 企业级项目（Feature-Sliced Design）

适合：大型应用、微前端架构

```
src/
├── app/                  # 应用初始化、全局配置
├── pages/                # 路由页面
├── widgets/              # 复杂 UI 块
├── features/             # 用户交互功能
├── entities/             # 业务实体
├── shared/               # 共享资源
└── assets/
```

## 关键规范

### 1. Composables vs Utils 区分

**composables/** - 响应式逻辑，使用 Vue API
- 使用 ref、computed、生命周期钩子
- 示例：useAuth.ts、useRequest.ts、useDarkMode.ts

**utils/** - 纯函数，无副作用
- 不涉及 Vue 导入
- 示例：formatDate.ts、debounce.ts、validators.ts

### 2. 组件命名规范

| 前缀 | 用途 | 示例 |
|------|------|------|
| `Base` | UI 基础组件 | BaseButton.vue、BaseInput.vue |
| `App` | 应用级组件 | AppHeader.vue、AppSidebar.vue |
| `The` | 单例组件 | TheModal.vue、TheToast.vue |
| 领域前缀 | 业务组件 | UserProfile.vue、OrderList.vue |

### 3. 文件命名约定

- **组件**: PascalCase - `UserProfile.vue`
- **composables**: camelCase 带 use 前缀 - `useAuth.ts`
- **工具函数**: camelCase - `formatDate.ts`
- **类型文件**: PascalCase - `UserTypes.ts`
- **常量**: UPPER_SNAKE_CASE - `CONSTANTS.ts`

### 4. 扁平化 vs 嵌套

推荐扁平结构配合描述性文件名：

```
# 推荐
features/project/
├── project.composable.ts
├── project.store.ts
├── project.types.ts
├── ProjectList.vue
└── ProjectItem.vue

# 不推荐（过深嵌套）
features/project/
├── composables/
│   └── useProject.ts
├── stores/
│   └── projectStore.ts
└── components/
    ├── list/
    │   └── ProjectList.vue
    └── item/
        └── ProjectItem.vue
```

### 5. API 层组织

```typescript
// api/index.ts - 基础配置
import axios from 'axios'

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 15000,
})

// api/modules/user.ts - 业务模块
import { apiClient } from '../index'

export const userApi = {
  login: (data: LoginParams) => apiClient.post('/auth/login', data),
  getUserInfo: () => apiClient.get('/user/info'),
  updateProfile: (data: UserProfile) => apiClient.put('/user/profile', data),
}
```

### 6. Store 组织（Pinia）

```typescript
// stores/modules/user.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  // State
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)
  
  // Getters
  const isLoggedIn = computed(() => !!token.value)
  
  // Actions
  const login = async (credentials: LoginParams) => {
    // implementation
  }
  
  return { token, userInfo, isLoggedIn, login }
})
```

## 配置示例

### TypeScript 路径别名

```json
// tsconfig.json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"],
      "@components/*": ["src/components/*"],
      "@composables/*": ["src/composables/*"],
      "@stores/*": ["src/stores/*"],
      "@utils/*": ["src/utils/*"],
      "@api/*": ["src/api/*"],
      "@types/*": ["src/types/*"]
    }
  }
}
```

### Vite 配置

```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
      '@components': resolve(__dirname, 'src/components'),
      '@composables': resolve(__dirname, 'src/composables'),
      '@stores': resolve(__dirname, 'src/stores'),
      '@utils': resolve(__dirname, 'src/utils'),
      '@api': resolve(__dirname, 'src/api'),
      '@types': resolve(__dirname, 'src/types'),
    },
  },
})
```

## 反模式警告

❌ **避免以下做法：**

1. 深层嵌套目录（超过 3 层）
2. 在组件中直接调用 API
3. 混合 composables 和 utils
4. 单体 store（所有状态放一起）
5. 跳过 TypeScript 严格模式
6. 不一致的命名规范

## 迁移指南

### 从混乱结构迁移

1. **创建新目录结构**
2. **移动组件** - 按业务领域分组
3. **提取 API** - 从组件中提取到 api/modules
4. **整理 composables** - 将复用逻辑移入 composables/
5. **拆分 store** - 按领域拆分为多个 Pinia stores
6. **更新导入** - 使用路径别名

## 参考资源

- [Vue 3 风格指南](https://vuejs.org/style-guide/)
- [Vue FAQ - 项目结构](https://vue-faq.org/en/development/project-structure.html)
- [Feature-Sliced Design](https://feature-sliced.design/)
