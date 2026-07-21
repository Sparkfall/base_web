# Vue TypeScript JSDoc 注释规范（原始资料）

> 来源：网络搜索整理
> 收集日期：2026年4月

---

## 一、基础格式规范

### 1.1 注释格式
- 使用 `/** */` 格式（JSDoc 风格）
- 注释应位于被注释代码的上方
- 单行注释使用单行格式，多行注释使用多行格式

```typescript
/** 单行注释示例 */
const MAX_RETRY_ATTEMPTS = 3

/**
 * 多行注释示例
 * 提供更详细的描述信息
 */
interface UserProfile {
  id: string
}
```

### 1.2 TypeScript 特有的简化规则
由于 TypeScript 自带类型注解，**避免在 JSDoc 中重复类型信息**：

```typescript
// ✅ 正确 - 不重复 TypeScript 类型
/**
 * 计算含税总价
 * @param price 商品基础价格
 * @param taxRate 税率（小数形式，如 0.08 表示 8%）
 * @param quantity 商品数量
 * @returns 含税总价
 */
export function calculateTotalWithTax(
  price: number, 
  taxRate: number, 
  quantity: number = 1
): number {
  const subtotal = price * quantity
  return subtotal * (1 + taxRate)
}

// ❌ 错误 - 避免重复类型注解
/**
 * @param {number} price - 商品价格
 * @returns {number} 总价
 */
```

---

## 二、Vue 单文件组件（SFC）文档化

### 2.1 Options API 与 export default
对于传统 Options API 或需要组件级 JSDoc 的情况：

```vue
<script lang="ts">
/**
 * 用户卡片组件
 * @displayName UserCard
 * @example
 * <UserCard 
 *   :user="currentUser" 
 *   @update="handleUpdate" 
 * />
 */
export default {
  name: 'UserCard',
  // ...
}
</script>

<script setup lang="ts">
// 组件逻辑
</script>
```

### 2.2 Script Setup 的解决方案
**重要**：`<script setup>` 是编译器语法糖，无法直接在其上添加 JSDoc。解决方案是**混合使用 `<script>` 和 `<script setup>`**：

```vue
<script lang="ts">
/**
 * 用户资料展示组件
 * 支持头像、用户名和简介的展示
 * @displayName UserProfile
 * @fires update - 当用户信息更新时触发
 */
export default {
  name: 'UserProfile',
}
</script>

<script setup lang="ts">
import { ref } from 'vue'

interface Props {
  /** 用户唯一标识 */
  userId: string
  /** 是否显示编辑按钮 */
  editable?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  editable: false
})

const emit = defineEmits<{
  /** 用户数据更新事件 */
  (e: 'update', userData: UserData): void
}>()
</script>
```

---

## 三、Props 文档化（TypeScript 方式）

### 3.1 使用接口定义 Props
```typescript
<script setup lang="ts">
/**
 * 按钮组件属性
 */
interface ButtonProps {
  /** 按钮尺寸 */
  size?: 'small' | 'medium' | 'large'
  /** 按钮类型 */
  type?: 'primary' | 'secondary' | 'danger'
  /** 是否禁用 */
  disabled?: boolean
  /** 点击事件处理函数 */
  onClick?: (event: MouseEvent) => void
}

withDefaults(defineProps<ButtonProps>(), {
  size: 'medium',
  type: 'primary',
  disabled: false
})
</script>
```

### 3.2 使用 @values 标签限制 Prop 值
```typescript
<script setup lang="ts">
/**
 * 图标组件
 */
interface Props {
  /**
   * 图标名称
   * @values 'home', 'user', 'settings', 'search'
   */
  name: string
  /**
   * 图标尺寸
   * @values 'sm', 'md', 'lg', 'xl'
   */
  size?: string
}

defineProps<Props>()
</script>
```

---

## 四、Emits 与事件文档化

```typescript
<script setup lang="ts">
const emit = defineEmits<{
  /**
   * 提交表单事件
   * @param formData 表单数据对象
   */
  (e: 'submit', formData: FormData): void
  
  /**
   * 取消操作事件
   * @param reason 取消原因
   */
  (e: 'cancel', reason: string): void
  
  /** 验证失败事件 */
  (e: 'validation-error', errors: ValidationError[]): void
}>()
</script>
```

---

## 五、Composable 函数文档化

```typescript
/**
 * 使用用户认证逻辑
 * @param options 配置选项
 * @returns 认证状态和操作方法
 * @example
 * const { user, login, logout } = useAuth({
 *   redirectUrl: '/dashboard'
 * })
 */
export function useAuth(options?: AuthOptions) {
  const user = ref<User | null>(null)
  const isAuthenticated = computed(() => !!user.value)
  
  /**
   * 用户登录
   * @param credentials 登录凭证
   * @throws {AuthError} 认证失败时抛出
   */
  async function login(credentials: LoginCredentials): Promise<void> {
    // 实现...
  }
  
  /**
   * 用户登出
   * @param redirect 登出后是否重定向
   */
  async function logout(redirect: boolean = true): Promise<void> {
    // 实现...
  }
  
  return {
    user: readonly(user),
    isAuthenticated,
    login,
    logout
  }
}
```

---

## 六、常用 JSDoc 标签速查

| 标签 | 用途 | 示例 |
|------|------|------|
| `@param` | 参数描述 | `@param id 用户ID` |
| `@returns` | 返回值描述 | `@returns 格式化后的日期字符串` |
| `@throws` | 可能抛出的错误 | `@throws {ValidationError} 验证失败时` |
| `@deprecated` | 标记已弃用 | `@deprecated 请使用 useAuthV2` |
| `@see` | 参考链接 | `@see https://docs.example.com` |
| `@link` | 内部链接 | `{@link UserService}` |
| `@example` | 使用示例 | `@example useUser()` |
| `@values` | 有效值列表 | `@values 'sm', 'md', 'lg'` |
| `@fires` | 触发的事件 | `@fires update` |
| `@slot` | 插槽文档 | `@slot 默认内容插槽` |
| `@slot` | 插槽作用域 | `@slot {user: User} 作用域数据` |

---

## 七、Slots 和 Scoped Slots 文档化

```vue
<template>
  <!-- 
    @slot 列表项内容
    @slot {item: T, index: number} 作用域数据
  -->
  <slot name="item" :item="item" :index="index" />
</template>
```

或使用 `vue-docgen-api` 支持的注释：

```vue
<script setup lang="ts">
/**
 * 数据列表组件
 * @slot default - 空状态显示内容
 * @slot item - 列表项内容，接收 { item, index, selected }
 * @slot header - 列表头部
 */
defineSlots<{
  default?: () => any
  item?: (props: { item: T, index: number, selected: boolean }) => any
  header?: () => any
}>()
</script>
```

---

## 八、最佳实践总结

1. **所有导出的函数/组件必须有完整 JSDoc**
   - 函数描述
   - 每个 `@param` 的描述（不要重复类型）
   - `@returns` 返回值描述

2. **常量与变量注释**
   ```typescript
   /** 最大重试次数 */
   const MAX_RETRY_ATTEMPTS = 3
   
   /** 用户认证令牌 */
   let authToken: string | null = null
   ```

3. **类和接口文档**
   ```typescript
   /**
    * 用户服务类
    * 提供用户认证和资料管理方法
    */
   export class UserService {
     /**
      * 使用邮箱和密码认证用户
      * @param email 用户邮箱地址
      * @param password 用户密码
      * @returns 认证令牌的 Promise
      */
     async authenticate(email: string, password: string): Promise<string> {
       // ...
     }
   }
   ```

4. **避免使用中文注释**（国际化团队规范）
   - 所有代码注释使用英文
   - 确保文档生成工具正确解析

5. **利用 TypeScript 访问修饰符替代 JSDoc**
   - 使用 `public`、`protected`、`private` 而非 `@public` 等标签
   - 使用 `readonly` 标记只读属性

---

## 九、VS Code 工具推荐

| 扩展名 | 功能 |
|--------|------|
| `salbert.comment-ts` | 自动生成 TypeScript 优化版 JSDoc 模板 |
| `Boning.formatjsdoccomments` | 格式化 JSDoc 注释对齐 |
| `Vue Language Features (Volar)` | Vue 3 TypeScript 支持 |

---

## 参考链接

1. [JSDoc Reference - TypeScript](https://www.typescriptlang.org/docs/handbook/jsdoc-supported-types.html)
2. [How to use JSDoc to document Vue component](https://stackoverflow.com/questions/72003493/how-to-use-jsdoc-to-document-a-vue-component-with-script-setup)
3. [Documenting components - Vue Styleguidist](https://vue-styleguidist.github.io/docs/Documenting.html)
4. [Mastering JSDoc for JavaScript Documentation](https://codingtarik.github.io/posts/mastering-jsdoc-for-javascript-documentation/)
