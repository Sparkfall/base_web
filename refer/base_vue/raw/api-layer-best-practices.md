# Vue 3 Axios API 层架构最佳实践（原始资料）

> 来源：网络搜索整理
> 收集日期：2026年4月

---

## 1. 项目结构与服务层架构

组织 API 层到专用的 `services/` 或 `api/` 目录，采用模块化组织：

```
src/
├── services/
│   ├── api/              # 核心 axios 配置
│   │   ├── index.ts      # Axios 实例 + 拦截器
│   │   └── interceptors.ts
│   └── modules/          # 领域特定 API 模块
│       ├── user.ts
│       └── posts.ts
├── composables/          # 可复用数据获取逻辑
│   └── useApi.ts
└── stores/              # Pinia stores（可选层）
    └── userStore.ts
```

**核心原则：** 将数据获取抽象到服务文件中，而非在组件中直接调用 axios。

---

## 2. Axios 实例配置

创建配置好的实例，而非使用全局 axios：

```javascript
// services/api/index.ts
import axios from 'axios';

const service = axios.create({
  baseURL: process.env.VUE_APP_API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json;charset=utf-8'
  }
});

export default service;
```

**环境配置：** 使用 `.env` 文件配置环境特定的 URL：

```bash
# .env.production
VUE_APP_API_BASE_URL=https://api.example.com
```

---

## 3. 拦截器模式

**请求拦截器**（认证令牌、加载状态、缓存清除）：

```javascript
service.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    // 防止 GET 请求缓存
    if (config.method === 'get') {
      config.params = { ...config.params, _t: Date.now() };
    }
    return config;
  },
  error => Promise.reject(error)
);
```

**响应拦截器**（错误处理、数据转换）：

```javascript
service.interceptors.response.use(
  response => {
    const res = response.data;
    if (res.code === 200) return res.data;

    handleBusinessError(res.code, res.message);
    return Promise.reject(new Error(res.message));
  },
  error => {
    handleError(error); // 集中式错误处理
    return Promise.reject(error);
  }
);
```

---

## 4. Service Module 模式

创建领域特定的 API 对象：

```javascript
// services/modules/user.ts
import { get, post } from '../api';

export const userApi = {
  login(data) {
    return post('/user/login', data);
  },
  getUserInfo(params) {
    return get('/user/info', params);
  },
  updateUserInfo(data) {
    return post('/user/update', data);
  }
};
```

---

## 5. Vue 3 Composition API 集成

使用 `<script setup>` 配合响应式状态管理：

```vue
<script setup>
import { ref, onMounted } from 'vue';
import { userApi } from '@/services/modules/user';

const users = ref([]);
const loading = ref(false);
const error = ref(null);

const loadUsers = async () => {
  try {
    loading.value = true;
    const response = await userApi.getUserList({ page: 1, size: 10 });
    users.value = response.list;
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
};

onMounted(loadUsers);
</script>
```

**自定义 Composables** 用于可复用数据获取：

```javascript
// composables/useApi.ts
export function useApi(apiFunc) {
  const data = ref(null);
  const loading = ref(false);
  const error = ref(null);

  const execute = async (...params) => {
    loading.value = true;
    try {
      data.value = await apiFunc(...params);
    } catch (err) {
      error.value = err;
    } finally {
      loading.value = false;
    }
  };

  return { data, loading, error, execute };
}
```

---

## 6. TypeScript 支持

为类型安全的 API 调用定义泛型类型：

```typescript
// types/api.ts
export interface ApiResponse<T = any> {
  code: number;
  message: string;
  data: T;
}

export interface PageParams {
  page: number;
  size: number;
}

// services/api/index.ts
export async function typedRequest<T = any>(
  config: AxiosRequestConfig
): Promise<T> {
  const response: AxiosResponse<ApiResponse<T>> = await service(config);
  return response.data.data;
}
```

---

## 7. 高级模式

**请求取消**（防止竞态条件）：

```javascript
import axios from 'axios';
let cancel;

function searchUsers(keyword) {
  if (cancel) cancel('Cancel previous request');

  return userApi.getUserList(
    { keyword }, 
    { cancelToken: new axios.CancelToken(c => cancel = c) }
  );
}
```

**指数退避重试机制**：

```javascript
export function requestWithRetry(config, maxRetries = 3) {
  return new Promise((resolve, reject) => {
    const attempt = (retryCount) => {
      service(config)
        .then(resolve)
        .catch(error => {
          if (retryCount < maxRetries && shouldRetry(error)) {
            setTimeout(() => attempt(retryCount + 1), 1000 * Math.pow(2, retryCount));
          } else {
            reject(error);
          }
        });
    };
    attempt(0);
  });
}
```

---

## 8. 与 Pinia 集成（可选）

对于复杂状态管理，结合 Pinia stores 和服务层：

```javascript
// stores/posts.ts
import { defineStore } from 'pinia';
import { postsApi } from '@/services/modules/posts';

export const usePostsStore = defineStore('posts', {
  state: () => ({ posts: [], loading: false }),

  actions: {
    async dispatchGetPosts() {
      this.loading = true;
      try {
        this.posts = await postsApi.getAll();
      } finally {
        this.loading = false;
      }
    }
  }
});
```

---

## 核心要点总结

1. **绝不在组件中直接使用 axios** - 始终通过服务层
2. **集中配置** - 一个带拦截器的 axios 实例处理横切关注点
3. **使用 Composition API** - 利用 `ref()` 和自定义 composables 实现清晰的数据获取
4. **处理清理** - 在 `onBeforeUnmount` 中取消请求以防止内存泄漏和竞态条件
5. **类型安全** - 使用 TypeScript 泛型实现 API 响应类型化
6. **环境感知** - 对不同环境端点使用 `VUE_APP_*` 环境变量

---

## 参考链接

1. [How to fetch data in Vue with Axios](https://coreui.io/answers/how-to-fetch-data-in-vue-with-axios/)
2. [Best Practices for Fetching Data in Vue.js](https://kodaschool.com/blog/best-practices-for-fetching-data-in-vue-js)
3. [Vue Axios Pinia Services Example](https://github.com/walter-0/vue-axios-pinia-services)
4. [Axios Patterns](https://github.com/smcampbell1234/axios-patterns)
5. [Vue Enterprise Boilerplate - Axios Discussion](https://github.com/chrisvfritz/vue-enterprise-boilerplate/issues/25)
