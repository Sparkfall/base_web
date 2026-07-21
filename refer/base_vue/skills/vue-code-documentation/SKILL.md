---
name: vue-code-documentation
description: Vue 3 代码注释与文档规范，涵盖 JSDoc、TypeScript 类型注释、组件文档化、文件头注释。当用户询问代码注释规范、如何写文档、Vue 组件文档、JSDoc 用法时触发使用。
---

# Vue 3 代码注释与文档规范

## 概述

本文档定义 Vue 3 + TypeScript 项目中的代码注释标准和文档化实践，包括 JSDoc 规范、组件文档化和类型注释。

## 注释原则

1. **自解释代码优先** - 好的命名比注释更重要
2. **为什么而非什么** - 注释解释意图，而非重复代码
3. **保持同步** - 代码变更时同步更新注释
4. **英文注释** - 统一使用英文（国际化团队协作）

## 注释类型

### 1. 文件头注释

每个源文件顶部应包含文件头注释：

```typescript
/**
 * @fileoverview User authentication composable
 * @description Provides reactive state and methods for user login/logout
 * @author Your Name
 * @date 2026-04-09
 * @version 1.0.0
 */

// 简版（推荐）
/**
 * User authentication composable
 * @description Reactive state and methods for user login/logout
 */
```

### 2. 函数/方法注释

```typescript
/**
 * Authenticates user with credentials
 * @param credentials - User login credentials
 * @param credentials.username - User's email or username
 * @param credentials.password - User's password
 * @returns Promise resolving to authentication result
 * @throws {AuthError} When credentials are invalid
 * @example
 * ```ts
 * const result = await login({
 *   username: 'user@example.com',
 *   password: 'password123'
 * })
 * ```
 */
async function login(credentials: LoginParams): Promise<AuthResult> {
  // implementation
}
```

### 3. 常量注释

```typescript
/** Maximum number of retry attempts for API calls */
const MAX_RETRY_ATTEMPTS = 3

/** Default pagination size */
const DEFAULT_PAGE_SIZE = 20

/** Regex pattern for validating email addresses */
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

/** Map of HTTP status codes to error messages */
const HTTP_ERRORS: Record<number, string> = {
  400: 'Bad Request',
  401: 'Unauthorized',
  403: 'Forbidden',
  404: 'Not Found',
  500: 'Internal Server Error',
}
```

### 4. 类型/接口注释

```typescript
/**
 * Represents a user entity in the system
 */
interface User {
  /** Unique identifier */
  id: string
  
  /** Display name shown in UI */
  username: string
  
  /** User's email address for notifications */
  email: string
  
  /** URL to user's avatar image */
  avatar?: string
  
  /** Account creation timestamp */
  createdAt: Date
}

/**
 * API response wrapper structure
 * @template T - Type of the response data
 */
interface ApiResponse<T = unknown> {
  /** Response status code */
  code: number
  
  /** Human-readable message */
  message: string
  
  /** Actual response payload */
  data: T
}
```

## Vue 单文件组件文档化

### 组件文档

```vue
<script lang="ts">
/**
 * User profile card component
 * @description Displays user information with avatar and actions
 * @example
 * ```vue
 * <UserProfileCard
 *   :user="currentUser"
 *   :show-actions="true"
 *   @edit="handleEdit"
 *   @delete="handleDelete"
 * />
 * ```
 */
export default {
  name: 'UserProfileCard',
}
</script>

<script setup lang="ts">
// Component logic
</script>
```

### Props 文档化

```vue
<script setup lang="ts">
/**
 * Button component with variants
 */
interface Props {
  /**
   * Visual style variant
   * @default 'primary'
   */
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost'
  
  /**
   * Button size
   * @default 'medium'
   */
  size?: 'small' | 'medium' | 'large'
  
  /**
   * Whether button is disabled
   * @default false
   */
  disabled?: boolean
  
  /**
   * Loading state - shows spinner
   * @default false
   */
  loading?: boolean
  
  /**
   * Icon component to display before label
   */
  icon?: Component
}

withDefaults(defineProps<Props>(), {
  variant: 'primary',
  size: 'medium',
  disabled: false,
  loading: false,
})
</script>
```

### Emits 文档化

```vue
<script setup lang="ts">
const emit = defineEmits<{
  /**
   * Emitted when button is clicked
   * @param event - Click event object
   */
  (e: 'click', event: MouseEvent): void
  
  /**
   * Emitted when button is hovered
   * @param event - Mouse enter event
   */
  (e: 'hover', event: MouseEvent): void
}>()
</script>
```

### Slots 文档化

```vue
<template>
  <div class="card">
    <!-- 
      Card header content
      @slot header - Header section of the card
    -->
    <div class="card-header">
      <slot name="header" />
    </div>
    
    <!-- 
      Main content area
      @slot default - Body content of the card
    -->
    <div class="card-body">
      <slot />
    </div>
    
    <!-- 
      Footer with actions
      @slot footer - Footer section with action buttons
      @binding {boolean} isValid - Whether form is valid
      @binding {Function} submit - Submit handler
    -->
    <div class="card-footer">
      <slot name="footer" :is-valid="isValid" :submit="submit" />
    </div>
  </div>
</template>
```

## Composables 文档化

```typescript
/**
 * Reactive dark mode composable
 * @description Manages dark mode state with localStorage persistence
 * @returns Dark mode state and toggle function
 * @example
 * ```vue
 * <script setup>
 * const { isDark, toggleDarkMode } = useDarkMode()
 * </script>
 * 
 * <template>
 *   <button @click="toggleDarkMode">
 *     {{ isDark ? '🌙' : '☀️' }}
 *   </button>
 * </template>
 * ```
 */
export function useDarkMode() {
  const isDark = useStorage('darkMode', false)
  
  /**
   * Toggle dark mode and apply to document
   */
  const toggleDarkMode = () => {
    isDark.value = !isDark.value
    document.documentElement.classList.toggle('dark', isDark.value)
  }
  
  return {
    /** Whether dark mode is active */
    isDark: readonly(isDark),
    /** Toggle dark mode on/off */
    toggleDarkMode,
  }
}
```

## JSDoc 标签速查

### 常用标签

| 标签 | 用途 | 示例 |
|------|------|------|
| `@param` | 参数说明 | `@param id - User unique identifier` |
| `@returns` | 返回值 | `@returns Formatted date string` |
| `@throws` | 抛出异常 | `@throws {ValidationError} When input is invalid` |
| `@example` | 使用示例 | `@example add(1, 2) // returns 3` |
| `@deprecated` | 废弃标记 | `@deprecated Use newFunction instead` |
| `@see` | 参考链接 | `@see https://docs.example.com` |
| `@todo` | 待办事项 | `@todo Add error handling` |
| `@ignore` | 忽略文档 | `@ignore Internal use only` |

### 高级标签

```typescript
/**
 * Calculate pagination metadata
 * @param total - Total number of items
 * @param page - Current page number (1-indexed)
 * @param pageSize - Items per page
 * @returns Pagination metadata object
 * @returns.totalPages - Total number of pages
 * @returns.hasNext - Whether there's a next page
 * @returns.hasPrev - Whether there's a previous page
 * @since 1.2.0
 * @author John Doe
 * @license MIT
 */
function calculatePagination(total: number, page: number, pageSize: number) {
  // implementation
}
```

## TypeScript 特有规范

### 不重复类型信息

❌ **避免重复 TypeScript 类型：**

```typescript
/**
 * @param {string} name - User name
 * @param {number} age - User age
 * @returns {boolean} Success status
 */
function createUser(name: string, age: number): boolean {
  // ...
}
```

✅ **推荐 - 只描述语义：**

```typescript
/**
 * Creates a new user in the system
 * @param name - Display name for the user
 * @param age - User's age in years (must be >= 18)
 * @returns Whether user creation succeeded
 */
function createUser(name: string, age: number): boolean {
  // ...
}
```

### 泛型文档化

```typescript
/**
 * Generic list filter function
 * @template T - Type of items in the list
 * @param list - Array of items to filter
 * @param predicate - Function to test each item
 * @returns Filtered array containing only matching items
 * @example
 * ```ts
 * const numbers = [1, 2, 3, 4, 5]
 * const evens = filter(numbers, n => n % 2 === 0)
 * // evens: [2, 4]
 * ```
 */
function filter<T>(list: T[], predicate: (item: T) => boolean): T[] {
  return list.filter(predicate)
}
```

## 类文档化

```typescript
/**
 * Service for managing user-related API operations
 * @implements {IUserService}
 */
class UserService {
  /** Base URL for user API endpoints */
  private readonly baseUrl: string
  
  /** HTTP client instance */
  private http: AxiosInstance
  
  /**
   * Creates an instance of UserService
   * @param http - Configured HTTP client
   * @param baseUrl - API base URL
   */
  constructor(http: AxiosInstance, baseUrl: string) {
    this.http = http
    this.baseUrl = baseUrl
  }
  
  /**
   * Fetches user by ID
   * @param id - User unique identifier
   * @returns User object or null if not found
   * @throws {ApiError} When API request fails
   */
  async getUserById(id: string): Promise<User | null> {
    // implementation
  }
}
```

## 注释模板

### VS Code 自定义代码片段

```json
// .vscode/snippets.code-snippets
{
  "File Header": {
    "prefix": "header",
    "body": [
      "/**",
      " * @fileoverview $1",
      " * @description $2",
      " */",
      ""
    ],
    "description": "File header comment"
  },
  "Function Doc": {
    "prefix": "funcdoc",
    "body": [
      "/**",
      " * $1",
      " * @param $2 - $3",
      " * @returns $4",
      " */"
    ],
    "description": "Function documentation"
  },
  "Vue Component Doc": {
    "prefix": "vuedoc",
    "body": [
      "/**",
      " * $1 component",
      " * @description $2",
      " * @example",
      " * ```vue",
      " * <$1 $3/>",
      " * ```",
      " */"
    ],
    "description": "Vue component documentation"
  }
}
```

## 代码审查清单

- [ ] 所有公共 API 都有 JSDoc 注释
- [ ] 函数描述说明"为什么"而非"做什么"
- [ ] 复杂逻辑有解释性注释
- [ ] 类型参数有 `@template` 文档
- [ ] 废弃代码有 `@deprecated` 标记
- [ ] 示例代码可以运行
- [ ] 注释与代码同步更新

## 工具推荐

| 工具 | 用途 |
|------|------|
| [TypeDoc](https://typedoc.org/) | TypeScript 文档生成 |
| [Vue Styleguidist](https://vue-styleguidist.github.io/) | Vue 组件文档 |
| [VitePress](https://vitepress.dev/) | 静态文档站点 |
| [JSDoc](https://jsdoc.app/) | JavaScript 文档标准 |

## 参考资源

- [JSDoc 官方文档](https://jsdoc.app/)
- [TypeScript Handbook - JSDoc](https://www.typescriptlang.org/docs/handbook/jsdoc-supported-types.html)
- [Vue Styleguidist - Documenting Components](https://vue-styleguidist.github.io/docs/Documenting.html)
