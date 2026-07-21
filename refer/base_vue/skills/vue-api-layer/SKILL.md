---
name: vue-api-layer
description: Vue 3 网络请求层封装规范，涵盖 Axios 配置、拦截器、错误处理、TypeScript 集成。当用户询问 Vue 网络请求封装、API 层设计、HTTP 客户端配置、请求拦截器时触发使用。
---

# Vue 3 API 层封装规范

## 概述

本文档定义 Vue 3 项目中网络请求层的标准封装方式，包括 Axios 配置、拦截器实现、错误处理和 TypeScript 类型支持。

## 核心原则

1. **不在组件中直接使用 axios** - 始终通过服务层
2. **集中配置** - 单一 axios 实例处理横切关注点
3. **模块化组织** - 按业务领域划分 API 模块
4. **类型安全** - TypeScript 泛型实现类型推断
5. **统一错误处理** - 拦截器中集中处理错误

## 目录结构

```
src/api/
├── index.ts           # Axios 实例配置
├── interceptors.ts    # 拦截器定义
├── types.ts           # API 相关类型
└── modules/           # 业务 API 模块
    ├── user.ts
    ├── order.ts
    └── product.ts
```

## 基础配置

### Axios 实例创建

```typescript
// api/index.ts
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import type { ApiResponse } from './types'

// 创建实例
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json;charset=utf-8',
  },
})

// 请求方法封装（带类型支持）
export function request<T = any>(config: AxiosRequestConfig): Promise<T> {
  return apiClient.request(config).then((res: AxiosResponse<ApiResponse<T>>) => res.data.data)
}

export function get<T = any>(url: string, params?: any): Promise<T> {
  return request<T>({ method: 'GET', url, params })
}

export function post<T = any>(url: string, data?: any): Promise<T> {
  return request<T>({ method: 'POST', url, data })
}

export function put<T = any>(url: string, data?: any): Promise<T> {
  return request<T>({ method: 'PUT', url, data })
}

export function del<T = any>(url: string, params?: any): Promise<T> {
  return request<T>({ method: 'DELETE', url, params })
}

export default apiClient
```

### 类型定义

```typescript
// api/types.ts
export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PageParams {
  page: number
  size: number
}

export interface PageResult<T> {
  list: T[]
  total: number
  page: number
  size: number
}

export interface ApiError {
  code: number
  message: string
  details?: Record<string, string[]>
}
```

## 拦截器实现

### 请求拦截器

```typescript
// api/interceptors.ts
import type { AxiosInstance, InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/stores/modules/auth'

export function setupInterceptors(instance: AxiosInstance) {
  // 请求拦截器
  instance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      // 添加认证 token
      const authStore = useAuthStore()
      if (authStore.token) {
        config.headers.Authorization = `Bearer ${authStore.token}`
      }

      // 防止 GET 请求缓存
      if (config.method?.toLowerCase() === 'get') {
        config.params = { ...config.params, _t: Date.now() }
      }

      // 显示 loading（可选）
      // showLoading()

      return config
    },
    (error) => {
      return Promise.reject(error)
    }
  )

  // 响应拦截器
  instance.interceptors.response.use(
    (response) => {
      // 隐藏 loading
      // hideLoading()

      const res = response.data

      // 业务状态码处理
      if (res.code !== 200) {
        handleBusinessError(res.code, res.message)
        return Promise.reject(new Error(res.message))
      }

      return response
    },
    (error) => {
      // 隐藏 loading
      // hideLoading()

      handleHttpError(error)
      return Promise.reject(error)
    }
  )
}

// 业务错误处理
function handleBusinessError(code: number, message: string) {
  switch (code) {
    case 401:
      // 未授权，跳转登录
      break
    case 403:
      // 无权限
      break
    case 404:
      // 资源不存在
      break
    default:
      // 显示错误消息
      console.error(message)
  }
}

// HTTP 错误处理
function handleHttpError(error: any) {
  if (error.response) {
    const status = error.response.status
    switch (status) {
      case 400:
        console.error('请求参数错误')
        break
      case 401:
        console.error('未授权，请重新登录')
        // 清除 token，跳转登录
        break
      case 403:
        console.error('拒绝访问')
        break
      case 404:
        console.error('请求地址不存在')
        break
      case 500:
        console.error('服务器内部错误')
        break
      default:
        console.error(`HTTP错误: ${status}`)
    }
  } else if (error.request) {
    console.error('网络请求失败，请检查网络')
  } else {
    console.error('请求配置错误:', error.message)
  }
}
```

## 业务模块封装

### 用户模块示例

```typescript
// api/modules/user.ts
import { get, post, put } from '../index'
import type { ApiResponse, PageParams, PageResult } from '../types'

// 类型定义
export interface UserInfo {
  id: string
  username: string
  email: string
  avatar?: string
  phone?: string
}

export interface LoginParams {
  username: string
  password: string
  captcha?: string
}

export interface LoginResult {
  token: string
  userInfo: UserInfo
  expires: number
}

// API 方法
export const userApi = {
  /** 用户登录 */
  login: (data: LoginParams) => post<LoginResult>('/auth/login', data),

  /** 获取用户信息 */
  getUserInfo: () => get<UserInfo>('/user/info'),

  /** 更新用户信息 */
  updateProfile: (data: Partial<UserInfo>) => put<UserInfo>('/user/profile', data),

  /** 修改密码 */
  changePassword: (data: { oldPassword: string; newPassword: string }) => 
    post('/user/change-password', data),

  /** 退出登录 */
  logout: () => post('/auth/logout'),
}
```

### 分页请求示例

```typescript
// api/modules/order.ts
import { get } from '../index'
import type { PageParams, PageResult } from '../types'

export interface OrderItem {
  id: string
  orderNo: string
  amount: number
  status: 'pending' | 'paid' | 'shipped' | 'completed'
  createTime: string
}

export interface OrderListParams extends PageParams {
  status?: string
  startTime?: string
  endTime?: string
}

export const orderApi = {
  /** 获取订单列表 */
  getOrderList: (params: OrderListParams) => 
    get<PageResult<OrderItem>>('/orders', params),

  /** 获取订单详情 */
  getOrderDetail: (id: string) => get<OrderItem>(`/orders/${id}`),
}
```

## 在组件中使用

### 基础使用

```vue
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { userApi } from '@/api/modules/user'
import type { UserInfo } from '@/api/modules/user'

const userInfo = ref<UserInfo | null>(null)
const loading = ref(false)

const fetchUserInfo = async () => {
  loading.value = true
  try {
    userInfo.value = await userApi.getUserInfo()
  } finally {
    loading.value = false
  }
}

onMounted(fetchUserInfo)
</script>
```

### 使用 Composable 封装

```typescript
// composables/useRequest.ts
import { ref, type Ref } from 'vue'

interface UseRequestOptions<T> {
  immediate?: boolean
  initialData?: T
  onSuccess?: (data: T) => void
  onError?: (error: Error) => void
}

export function useRequest<T = any>(
  apiFunc: (...args: any[]) => Promise<T>,
  options: UseRequestOptions<T> = {}
) {
  const { immediate = false, initialData, onSuccess, onError } = options

  const data = ref<T | undefined>(initialData) as Ref<T | undefined>
  const loading = ref(false)
  const error = ref<Error | null>(null)

  const execute = async (...args: any[]) => {
    loading.value = true
    error.value = null

    try {
      const result = await apiFunc(...args)
      data.value = result
      onSuccess?.(result)
      return result
    } catch (err) {
      const e = err instanceof Error ? err : new Error(String(err))
      error.value = e
      onError?.(e)
      throw e
    } finally {
      loading.value = false
    }
  }

  if (immediate) {
    execute()
  }

  return { data, loading, error, execute }
}

// 使用示例
const { data: userList, loading, execute: fetchUsers } = useRequest(userApi.getUserList, {
  immediate: true,
})
```

## 高级特性

### 请求取消

```typescript
import axios from 'axios'

let cancelTokenSource: CancelTokenSource | null = null

export function searchUsers(keyword: string) {
  // 取消之前的请求
  if (cancelTokenSource) {
    cancelTokenSource.cancel('Cancelled by new request')
  }

  cancelTokenSource = axios.CancelToken.source()

  return apiClient.get('/users/search', {
    params: { keyword },
    cancelToken: cancelTokenSource.token,
  })
}

// 组件卸载时取消
onBeforeUnmount(() => {
  if (cancelTokenSource) {
    cancelTokenSource.cancel('Component unmounted')
  }
})
```

### 重试机制

```typescript
export async function requestWithRetry<T>(
  config: AxiosRequestConfig,
  maxRetries = 3
): Promise<T> {
  let lastError: any

  for (let i = 0; i <= maxRetries; i++) {
    try {
      return await request<T>(config)
    } catch (error) {
      lastError = error

      // 只有网络错误才重试
      if (!isNetworkError(error) || i === maxRetries) {
        throw error
      }

      // 指数退避
      await delay(1000 * Math.pow(2, i))
    }
  }

  throw lastError
}

function isNetworkError(error: any): boolean {
  return !error.response && error.request
}

function delay(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms))
}
```

## 环境配置

### 环境变量

```bash
# .env.development
VITE_API_BASE_URL=http://localhost:3000/api
VITE_API_TIMEOUT=15000

# .env.production
VITE_API_BASE_URL=https://api.example.com
VITE_API_TIMEOUT=30000
```

### Vite 代理配置

```typescript
// vite.config.ts
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:3000',
        changeOrigin: true,
        // rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
```

## 错误处理最佳实践

1. **拦截器中处理通用错误** - 如 401 跳转登录
2. **业务错误组件内处理** - 如表单验证错误
3. **网络错误统一提示** - Toast 或 Modal 提示
4. **错误日志上报** - 生产环境上报到监控系统

```typescript
// 全局错误处理
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // 上报错误
    if (import.meta.env.PROD) {
      reportError({
        type: 'api',
        message: error.message,
        stack: error.stack,
        url: error.config?.url,
      })
    }

    return Promise.reject(error)
  }
)
```

## 参考资源

- [Axios 官方文档](https://axios-http.com/)
- [Vue 3 组合式函数](https://vuejs.org/guide/reusability/composables.html)
- [TypeScript 泛型](https://www.typescriptlang.org/docs/handbook/2/generics.html)
