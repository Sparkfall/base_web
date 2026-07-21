# Vue 3 数据持久化最佳实践（原始资料）

> 来源：网络搜索整理
> 收集日期：2026年4月

---

## 1. 封装存储逻辑（不在组件中直接使用）

避免在组件中直接调用 `localStorage`。而是创建工具类或 composable：

```javascript
// utils/storage.js
export class LocalStorageHandler {
  static getItem(key) {
    try {
      const item = localStorage.getItem(key);
      return item ? JSON.parse(item) : null;
    } catch (error) {
      console.error(`Error retrieving from localStorage: ${error}`);
      return null;
    }
  }

  static setItem(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.error(`Error setting localStorage: ${error}`);
    }
  }

  static removeItem(key) {
    localStorage.removeItem(key);
  }
  
  static clear() {
    localStorage.clear();
  }
}

// Session Storage 变体
export const Session = {
  set(key, val) {
    window.sessionStorage.setItem(key, JSON.stringify(val));
  },
  get(key) {
    const json = window.sessionStorage.getItem(key);
    return json ? JSON.parse(json) : null;
  },
  remove(key) {
    window.sessionStorage.removeItem(key);
  },
  clear() {
    window.sessionStorage.clear();
  }
};
```

---

## 2. 使用 Vue 3 Composables 实现响应式

创建可自动与存储同步的复用 composables：

```javascript
// composables/useStorage.js
import { ref, watch, onMounted } from 'vue';
import { LocalStorageHandler } from '@/utils/storage';

export function useStorage(key, defaultValue) {
  const storedValue = ref(defaultValue);

  onMounted(() => {
    const saved = LocalStorageHandler.getItem(key);
    if (saved !== null) {
      storedValue.value = saved;
    }
  });

  watch(storedValue, (newValue) => {
    LocalStorageHandler.setItem(key, newValue);
  }, { deep: true });

  return storedValue;
}

// 组件中使用
export function useDarkMode() {
  const isDarkMode = useStorage('darkMode', false);
  
  const toggleDarkMode = () => {
    isDarkMode.value = !isDarkMode.value;
    document.documentElement.classList.toggle('dark', isDarkMode.value);
  };
  
  return { isDarkMode, toggleDarkMode };
}
```

---

## 3. 使用 Pinia 配合持久化插件（推荐用于状态管理）

```bash
npm install pinia-plugin-persistedstate
```

```javascript
// main.js
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate';

const pinia = createPinia();
pinia.use(piniaPluginPersistedstate);

// stores/auth.js
import { defineStore } from 'pinia';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: null,
    preferences: { theme: 'light' }
  }),
  actions: {
    login(userData) {
      this.user = userData.user;
      this.token = userData.token;
    },
    logout() {
      this.user = null;
      this.token = null;
    }
  },
  persist: {
    key: 'my-app-auth',
    storage: localStorage, // 或 sessionStorage
    paths: ['token', 'preferences'] // 仅持久化特定字段
  }
});
```

**注意：** 如果使用 `sessionStorage` 配合 Pinia，可能需要显式指定序列化器：

```javascript
persist: {
  storage: sessionStorage,
  serializer: {
    deserialize: JSON.parse,
    serialize: JSON.stringify
  }
}
```

---

## 4. 选择合适的存储类型

| 特性 | localStorage | sessionStorage | IndexedDB |
|------|-------------|----------------|-----------|
| **持久性** | 直到手动清除 | 标签页会话期间 | 直到手动清除 |
| **容量** | ~5-10MB | ~5-10MB | 更大（数百MB） |
| **作用域** | 域名范围内 | 标签页特定 | 域名范围内 |
| **使用场景** | 用户偏好、认证令牌 | 表单草稿、向导步骤 | 大数据集、离线应用 |

---

## 5. TypeScript 类型安全

```typescript
// types/storage.ts
export type StorageKeys = 'user-data' | 'auth-token' | 'app-theme' | 'form-draft';

export type StorageValues = {
  'user-data': { id: string; name: string };
  'auth-token': string;
  'app-theme': 'light' | 'dark';
  'form-draft': Record<string, any>;
};

// 类型化包装器
export function getTypedItem<K extends StorageKeys>(
  key: K
): StorageValues[K] | null {
  return LocalStorageHandler.getItem(key);
}
```

---

## 6. 安全最佳实践

- **绝不存储敏感数据**：密码、信用卡或个人信息
- **数据清理**：显示存储数据时进行 XSS 防护
- **加密**：对于半敏感数据（如令牌），考虑加密：

```javascript
import { encrypt, decrypt } from '@/utils/crypto';

const secureStorage = {
  set(key, value) {
    localStorage.setItem(key, encrypt(JSON.stringify(value)));
  },
  get(key) {
    const encrypted = localStorage.getItem(key);
    return encrypted ? JSON.parse(decrypt(encrypted)) : null;
  }
};
```

---

## 7. 错误处理与边界情况

```javascript
export function safeStorageOperation(operation) {
  try {
    // 检查存储是否可用
    if (!window.localStorage) {
      console.warn('localStorage not supported');
      return null;
    }
    
    // 检查存储配额
    if (operation === 'set') {
      const testKey = '__storage_test__';
      localStorage.setItem(testKey, 'test');
      localStorage.removeItem(testKey);
    }
    
    return operation();
  } catch (e) {
    if (e.name === 'QuotaExceededError') {
      console.error('Storage quota exceeded');
    }
    return null;
  }
}
```

---

## 8. 会话特定模式

用于多步表单或临时数据：

```javascript
// composables/useSessionForm.js
import { ref, onMounted, onBeforeUnmount } from 'vue';

export function useSessionForm(formKey) {
  const formData = ref({});
  
  onMounted(() => {
    const saved = sessionStorage.getItem(formKey);
    if (saved) {
      formData.value = JSON.parse(saved);
    }
  });
  
  const saveDraft = () => {
    sessionStorage.setItem(formKey, JSON.stringify(formData.value));
  };
  
  const clearDraft = () => {
    sessionStorage.removeItem(formKey);
  };
  
  // 可选：卸载时自动保存
  onBeforeUnmount(() => {
    if (Object.keys(formData.value).length > 0) {
      saveDraft();
    }
  });
  
  return { formData, saveDraft, clearDraft };
}
```

---

## 9. 跨标签页同步

对于 localStorage，监听跨标签页变化：

```javascript
window.addEventListener('storage', (e) => {
  if (e.key === 'auth-token') {
    if (!e.newValue) {
      // 用户在另一标签页登出
      window.location.reload();
    }
  }
});
```

---

## 总结清单

- ✅ 将存储操作包装在工具/服务中
- ✅ 使用 Vue 3 Composables 实现响应式存储同步
- ✅ 使用 Pinia + `pinia-plugin-persistedstate` 管理全局状态
- ✅ 为键和值实现 TypeScript 类型
- ✅ 为配额超出错误添加 try-catch 块
- ✅ 临时/标签页特定数据使用 `sessionStorage`
- ✅ 长期偏好设置使用 `localStorage`
- ✅ 大数据集或离线应用考虑 IndexedDB
- ✅ 绝不存储密码或未加密敏感数据
- ✅ 验证和清理从存储检索的数据

---

## 参考链接

1. [How to use Vue with sessionStorage](https://coreui.io/answers/how-to-use-vue-with-sessionstorage/)
2. [How to Persist User Data with LocalStorage in Vue](https://alexop.dev/posts/how-to-persist-user-data-with-localstorage-in-vue/)
3. [Client-Side Storage - Vue.js Cookbook](https://vuejs.org/v2/cookbook/client-side-storage.html)
4. [Pinia Persisted State Plugin](https://prazdevs.github.io/pinia-plugin-persistedstate/)
