---
name: vue-data-persistence
description: Vue 3 数据持久化规范，涵盖 localStorage、sessionStorage、Pinia 持久化插件、数据加密、跨标签页同步。当用户询问数据持久化、状态保存、本地存储、Pinia 数据持久化时触发使用。
---

# Vue 3 数据持久化规范

## 概述

本文档定义 Vue 3 项目中数据持久化的标准实践，包括浏览器存储 API 的封装、Pinia 状态持久化、数据安全和类型安全。

## 存储类型选择

| 存储方式           | 容量       | 持久性        | 使用场景           |
| -------------- | -------- | ---------- | -------------- |
| localStorage   | ~5-10MB  | 永久（除非手动清除） | 用户偏好、认证令牌、主题设置 |
| sessionStorage | ~5-10MB  | 标签页关闭即清除   | 表单草稿、临时状态、向导步骤 |
| IndexedDB      | 较大（数百MB） | 永久         | 离线应用、大数据集、文件缓存 |
| Cookie         | ~4KB     | 可设置过期时间    | 需要随请求发送的数据     |

## 基础封装

### Storage 工具类

```typescript
// utils/storage.ts
const isClient = typeof window !== 'undefined'

class StorageWrapper {
  private storage: Storage
  private prefix: string

  constructor(storage: Storage, prefix = 'app_') {
    this.storage = storage
    this.prefix = prefix
  }

  private getKey(key: string): string {
    return `${this.prefix}${key}`
  }

  get<T = any>(key: string): T | null {
    if (!isClient) return null

    try {
      const item = this.storage.getItem(this.getKey(key))
      return item ? JSON.parse(item) : null
    } catch (error) {
      console.error(`Storage get error [${key}]:`, error)
      return null
    }
  }

  set<T = any>(key: string, value: T): void {
    if (!isClient) return

    try {
      this.storage.setItem(this.getKey(key), JSON.stringify(value))
    } catch (error) {
      if (error instanceof DOMException && error.name === 'QuotaExceededError') {
        console.error('Storage quota exceeded')
        // 可选：清理旧数据
      } else {
        console.error(`Storage set error [${key}]:`, error)
      }
    }
  }

  remove(key: string): void {
    if (!isClient) return
    this.storage.removeItem(this.getKey(key))
  }

  clear(): void {
    if (!isClient) return

    // 只清除带前缀的键
    const keysToRemove: string[] = []
    for (let i = 0; i < this.storage.length; i++) {
      const key = this.storage.key(i)
      if (key?.startsWith(this.prefix)) {
        keysToRemove.push(key)
      }
    }
    keysToRemove.forEach(key => this.storage.removeItem(key))
  }

  clearAll(): void {
    if (!isClient) return
    this.storage.clear()
  }
}

// 导出实例
export const local = new StorageWrapper(localStorage, 'app_')
export const session = new StorageWrapper(sessionStorage, 'app_session_')

// 便捷函数
export const storage = {
  local,
  session,
}
```

## 响应式 Storage Composable

### useStorage

```typescript
// composables/useStorage.ts
import { ref, watch, type Ref } from 'vue'
import { local, session } from '@/utils/storage'

type StorageType = 'local' | 'session'

export function useStorage<T>(
  key: string,
  defaultValue: T,
  type: StorageType = 'local'
): Ref<T> {
  const storage = type === 'local' ? local : session

  // 初始化时从 storage 读取
  const storedValue = storage.get<T>(key)
  const data = ref<T>(storedValue !== null ? storedValue : defaultValue) as Ref<T>

  // 监听变化并保存到 storage
  watch(
    data,
    (newValue) => {
      storage.set(key, newValue)
    },
    { deep: true }
  )

  return data
}

// 使用示例
export function useTheme() {
  const isDark = useStorage('darkMode', false)

  const toggleTheme = () => {
    isDark.value = !isDark.value
    document.documentElement.classList.toggle('dark', isDark.value)
  }

  return { isDark, toggleTheme }
}
```

### useSessionForm

```typescript
// composables/useSessionForm.ts
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { session } from '@/utils/storage'

export function useSessionForm<T extends Record<string, any>>(
  formKey: string,
  defaultValues: T
) {
  const formData = ref<T>({ ...defaultValues })
  const isRestored = ref(false)

  // 组件挂载时恢复数据
  onMounted(() => {
    const saved = session.get<T>(formKey)
    if (saved) {
      formData.value = { ...defaultValues, ...saved }
      isRestored.value = true
    }
  })

  // 保存草稿
  const saveDraft = () => {
    session.set(formKey, formData.value)
  }

  // 清除草稿
  const clearDraft = () => {
    session.remove(formKey)
    formData.value = { ...defaultValues }
  }

  // 自动保存（防抖）
  let autoSaveTimer: NodeJS.Timeout | null = null

  const debouncedSave = () => {
    if (autoSaveTimer) clearTimeout(autoSaveTimer)
    autoSaveTimer = setTimeout(saveDraft, 1000)
  }

  // 页面关闭前保存
  onBeforeUnmount(() => {
    if (autoSaveTimer) clearTimeout(autoSaveTimer)
    // 如果有数据，保存
    if (Object.keys(formData.value).some(k => formData.value[k] !== defaultValues[k])) {
      saveDraft()
    }
  })

  return {
    formData,
    isRestored,
    saveDraft,
    clearDraft,
    debouncedSave,
  }
}
```

## Pinia 持久化

### 安装插件

```bash
npm install pinia-plugin-persistedstate
```

### 基础配置

```typescript
// main.ts
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'
import App from './App.vue'

const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)

createApp(App).use(pinia).mount('#app')
```

### Store 持久化配置

```typescript
// stores/modules/auth.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)
  const permissions = ref<string[]>([])

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => permissions.value.includes('admin'))

  const login = async (credentials: LoginParams) => {
    const res = await loginApi(credentials)
    token.value = res.token
    userInfo.value = res.userInfo
    permissions.value = res.permissions
  }

  const logout = () => {
    token.value = ''
    userInfo.value = null
    permissions.value = []
  }

  return {
    token,
    userInfo,
    permissions,
    isLoggedIn,
    isAdmin,
    login,
    logout,
  }
}, {
  persist: {
    key: 'myapp_auth',  // 自定义存储键
    storage: localStorage,
    paths: ['token', 'userInfo'],  // 只持久化指定字段
    beforeRestore: (context) => {
      // 恢复前钩子
      console.log('Before restore:', context)
    },
    afterRestore: (context) => {
      // 恢复后钩子
      console.log('After restore:', context)
    },
  },
})
```

### 高级持久化配置

```typescript
// 使用 sessionStorage
persist: {
  storage: sessionStorage,
}

// 使用自定义序列化
persist: {
  serializer: {
    serialize: JSON.stringify,
    deserialize: JSON.parse,
  },
}

// 条件持久化
persist: {
  beforeRestore: (context) => {
    // 检查 token 是否过期
    const stored = context.store
    if (stored.expiresAt && Date.now() > stored.expiresAt) {
      // 清除过期数据
      localStorage.removeItem(context.options.key)
    }
  },
}
```

## 数据加密

### 简单加密封装

```typescript
// utils/crypto.ts
import CryptoJS from 'crypto-js'

const SECRET_KEY = import.meta.env.VITE_STORAGE_KEY || 'default-key'

export const crypto = {
  encrypt(data: string): string {
    return CryptoJS.AES.encrypt(data, SECRET_KEY).toString()
  },

  decrypt(encryptedData: string): string {
    const bytes = CryptoJS.AES.decrypt(encryptedData, SECRET_KEY)
    return bytes.toString(CryptoJS.enc.Utf8)
  },
}

// 加密存储包装器
export const secureStorage = {
  get<T = any>(key: string): T | null {
    const encrypted = localStorage.getItem(key)
    if (!encrypted) return null

    try {
      const decrypted = crypto.decrypt(encrypted)
      return JSON.parse(decrypted)
    } catch {
      return null
    }
  },

  set<T = any>(key: string, value: T): void {
    const encrypted = crypto.encrypt(JSON.stringify(value))
    localStorage.setItem(key, encrypted)
  },

  remove(key: string): void {
    localStorage.removeItem(key)
  },
}
```

## 跨标签页同步

### 监听 Storage 事件

```typescript
// composables/useStorageSync.ts
import { onMounted, onUnmounted } from 'vue'

export function useStorageSync(callback: (key: string, newValue: any) => void) {
  const handleStorage = (event: StorageEvent) => {
    if (event.key && event.newValue) {
      try {
        const value = JSON.parse(event.newValue)
        callback(event.key, value)
      } catch {
        callback(event.key, event.newValue)
      }
    }
  }

  onMounted(() => {
    window.addEventListener('storage', handleStorage)
  })

  onUnmounted(() => {
    window.removeEventListener('storage', handleStorage)
  })
}

// 在 auth store 中使用
export const useAuthStore = defineStore('auth', () => {
  // ... store 定义

  // 监听其他标签页的登出
  useStorageSync((key, value) => {
    if (key === 'myapp_auth') {
      const parsed = JSON.parse(value || '{}')
      if (!parsed.token && token.value) {
        // 其他标签页登出了，当前标签页也登出
        logout()
        window.location.reload()
      }
    }
  })

  return { /* ... */ }
})
```

## 安全最佳实践

### 存储敏感数据的注意事项

❌ **不要存储：**

- 密码明文
- 信用卡信息
- 个人隐私数据（身份证号、手机号等）
- 大量业务数据

✅ **可以存储：**

- 认证 token（建议加密）
- 用户偏好设置
- UI 状态（主题、侧边栏展开状态）
- 非敏感的用户信息

### Token 存储策略

```typescript
// 推荐：内存 + localStorage 双重存储
const useAuthStore = defineStore('auth', () => {
  // 内存中的 token（页面刷新丢失）
  const tokenInMemory = ref<string>('')

  // 从 storage 恢复
  const initToken = () => {
    const stored = secureStorage.get<string>('token')
    if (stored) {
      tokenInMemory.value = stored
    }
  }

  const setToken = (token: string) => {
    tokenInMemory.value = token
    secureStorage.set('token', token)
  }

  const clearToken = () => {
    tokenInMemory.value = ''
    secureStorage.remove('token')
  }

  return {
    token: tokenInMemory,
    initToken,
    setToken,
    clearToken,
  }
})
```

## 清理策略

### 自动清理过期数据

```typescript
// utils/storageCleanup.ts
const CLEANUP_INTERVAL = 24 * 60 * 60 * 1000 // 24小时

export function setupStorageCleanup() {
  const cleanup = () => {
    const now = Date.now()

    // 遍历所有 localStorage
    for (let i = localStorage.length - 1; i >= 0; i--) {
      const key = localStorage.key(i)
      if (!key?.startsWith('app_')) continue

      try {
        const item = localStorage.getItem(key)
        if (!item) continue

        const parsed = JSON.parse(item)
        // 检查是否有过期时间
        if (parsed._expires && parsed._expires < now) {
          localStorage.removeItem(key)
          console.log(`Cleaned up expired item: ${key}`)
        }
      } catch {
        // 非 JSON 数据，跳过
      }
    }
  }

  // 页面加载时执行
  cleanup()

  // 定期执行
  setInterval(cleanup, CLEANUP_INTERVAL)
}

// 使用
// main.ts
setupStorageCleanup()
```

## TypeScript 类型安全

### 类型化存储键

```typescript
// types/storage.ts
export type StorageKey = 
  | 'user-info'
  | 'auth-token'
  | 'app-theme'
  | 'sidebar-collapsed'
  | 'recent-views'

export type StorageSchema = {
  'user-info': UserInfo
  'auth-token': string
  'app-theme': 'light' | 'dark' | 'auto'
  'sidebar-collapsed': boolean
  'recent-views': string[]
}

// 类型安全包装器
export function typedGet<K extends StorageKey>(
  key: K
): StorageSchema[K] | null {
  return storage.local.get(key)
}

export function typedSet<K extends StorageKey>(
  key: K,
  value: StorageSchema[K]
): void {
  storage.local.set(key, value)
}
```

## 参考资源

- [MDN - Web Storage API](https://developer.mozilla.org/zh-CN/docs/Web/API/Web_Storage_API)
- [Pinia Plugin Persistedstate](https://prazdevs.github.io/pinia-plugin-persistedstate/)
- [CryptoJS](https://cryptojs.gitbook.io/docs/)
