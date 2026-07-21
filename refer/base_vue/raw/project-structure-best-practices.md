# Vue 3 项目结构与文件架构最佳实践（原始资料）

> 来源：网络搜索整理
> 收集日期：2026年4月

---

## 推荐目录结构

### 小型项目（扁平结构）
```
src/
├── components/       # 所有组件扁平存放 (BaseButton, PokemonList)
├── composables/      # usePokemon, useAuth
├── views/            # Home.vue, PokemonDetail.vue
├── router/
├── stores/
├── utils/            # validators, helpers
├── assets/
└── main.ts
```

### 中大型项目（基于功能/模块）
```
src/
├── api/                  # API 层
│   ├── modules/          # 按业务领域划分
│   │   ├── user.ts
│   │   └── order.ts
│   └── index.ts
├── components/
│   ├── base/             # UI 基础组件 (Button, Input)
│   └── business/         # 业务共享组件
├── composables/          # 响应式逻辑: useAuth, useRequest
├── layouts/              # DefaultLayout, AdminLayout
├── router/
│   ├── modules/          # 按功能划分的路由模块
│   └── index.ts
├── stores/               # Pinia 状态管理
│   ├── modules/
│   └── index.ts
├── types/                # 全局 TypeScript 类型定义
├── utils/                # 纯工具函数（无 Vue 响应式）
├── views/                # 页面组件
│   ├── user/
│   └── order/
└── main.ts
```

### 企业级/复杂应用（Feature-Sliced Design - FSD）
```
src/
├── app/                  # 全局设置、providers、App.vue
├── pages/                # 完整页面（路由）
├── widgets/              # 复杂 UI 块 (UserProfile, IssueList)
├── features/             # 用户交互 (Login, AddToCart)
│   ├── pokemon/
│   └── user/
├── entities/             # 业务模型 (User, Product, Order)
├── shared/               # 可复用工具、UI kit、API
│   ├── ui/
│   ├── lib/
│   └── api/
└── assets/
```

---

## 2025-2026 关键最佳实践

### 1. 按功能/领域划分，而非文件类型
不要将所有组件放在一起，而是按业务领域分组（user/, order/, pokemon/）。这能保持相关文件邻近，改善 IDE 导航。

### 2. 关键区分：Composables vs Utils
- **`composables/`** - 包含使用 Vue Composition API 的响应式逻辑（refs, computed, 生命周期钩子）。例如：`useAuth.ts`, `useRequest.ts`
- **`utils/`** - 包含无副作用的纯函数（formatDate, debounce, validators）。此处不允许 Vue 导入。

### 3. 扁平文件命名约定
使用描述性文件名代替深层嵌套：
```
features/project/
├── project.composable.ts
├── project.store.ts
├── project.types.ts
├── project.utils.ts
├── ProjectList.vue
└── ProjectItem.vue
```
**好处：** 在 IDE 中输入 "project..." 可立即找到所有相关文件；减少认知负担。

### 4. 组件命名标准

| 前缀 | 用途 | 示例 |
|------|------|------|
| `Base` | UI 原语（按钮、输入框） | `BaseButton.vue` |
| `App` | 应用级组件 | `AppHeader.vue`, `AppFooter.vue` |
| `The` | 全局注册的单例 | `TheModal.vue` |
| 功能前缀 | 分组相关组件 | `TodoList.vue`, `TodoListItem.vue` |

### 5. Pinia 状态管理标准
Vuex 已视为遗留。使用 **Pinia** 配合 Composition API 风格：

```typescript
export const useUserStore = defineStore('user', () => {
  const token = ref('')
  const isLoggedIn = computed(() => !!token.value)
  const login = async () => { /* ... */ }
  
  return { token, isLoggedIn, login }
})
```

**关键：** 解构时使用 `storeToRefs()` 以保持响应式。

### 6. TypeScript 配置
- 在 `tsconfig.json` 中启用 **严格模式**
- 使用 `defineProps`/`defineEmits` 配合泛型
- 扩展 Vue Router 类型以支持路由元字段
- 类型共存：全局类型放在 `types/`，功能相关类型靠近组件

### 7. Service Layer 模式
将 API 调用移出组件：
```
services/
├── http.ts           # Axios/fetch 实例
├── userService.ts    # 用户相关 API 调用
└── pokemonService.ts
```

### 8. 测试组织
一致地选择一种方法：
- **同位置：** `MyComponent.vue` + `MyComponent.spec.ts`（推荐）
- **分离：** `tests/components/MyComponent.spec.ts`

---

## 应避免的反模式

1. **深层文件夹嵌套** - 使导航痛苦；优先选择扁平结构和描述性名称
2. **组件中的 API 调用** - 造成混乱和紧耦合
3. **混合 composables 和 utils** - 导致纯函数中出现响应式逻辑
4. **大型组件** - 保持组件小巧且单一职责
5. **跳过 TypeScript 严格模式** - 失去早期警告优势
6. **单体状态存储** - 按领域拆分 Pinia 存储（user, product, cart）

---

## 2026 新兴趋势

- **Monorepo 架构** 用于管理后台（分离 UI 组件、工具和业务模块）
- **微前端** 用于企业级应用
- **AI 辅助开发** - 集成到 CLI 工作流中的 Linting 和脚手架工具
- **Feature-Sliced Design (FSD)** 在复杂应用中作为标准获得关注

---

## 参考链接

1. [How to Structure Vue Projects](https://alexop.dev/posts/how-to-structure-vue-projects/)
2. [Vue 3 + TypeScript Best Practices: 2025 Enterprise Architecture Guide](https://eastondev.com/blog/en/posts/dev/20251124-vue3-typescript-best-practices/)
3. [Vue 3 project structure - Vue FAQ](https://vue-faq.org/en/development/project-structure.html)
4. [Vue Best Practices in 2026](https://onehorizon.ai/blog/vue-best-practices-in-2026-architecting-for-speed-scale-and-sanity)
5. [Vue 3 Project Structure — What Goes Where](https://superiortech.io/vue-3-project-structure-what-goes-where-and-why/)
