# Vue 基础模板工程创建工作流

> 本文档记录了从 0 开始构建可迁移 Vue 基础模板工程的完整工作流程，可供后续类似项目复用参考。
> 
> 创建日期：2026-04-09

---

## 工作流概述

本工作流分为四个主要阶段：

1. **需求分析与规划** - 明确模板工程需要包含的规范内容
2. **资料收集** - 收集官方文档和最佳实践
3. **原始资料整理** - 保存原始搜索资料到 `raw/` 目录
4. **Skill 文档生成** - 将规范整理为可复用的 Skill 文档

---

## 阶段一：需求分析与规划

### 1.1 确定模板工程范围

对于 Vue 基础模板工程，需要涵盖以下规范模块：

| 模块    | 内容                      | 优先级 |
| ----- | ----------------------- | --- |
| 项目结构  | 目录组织、命名规范、文件架构          | P0  |
| 网络请求  | Axios 封装、API 层设计、拦截器    | P0  |
| 数据持久化 | Storage 封装、Pinia 持久化    | P1  |
| 代码注释  | JSDoc 规范、组件文档化          | P1  |
| 开发工具  | ESLint、Prettier、Vite 配置 | P2  |
| 测试规范  | Vitest、Vue Test Utils   | P2  |

### 1.2 创建目录结构

```bash
mkdir -p raw skills
```

目录说明：

- `raw/` - 存放收集的原始资料和最佳实践
- `skills/` - 存放整理后的 Skill 规范文档

---

## 阶段二：资料收集

### 2.1 收集官方文档链接

收集目标框架的官方文档、API 参考、风格指南：

**收集内容清单：**

- [ ] 框架官方文档主站
- [ ] 中文文档镜像
- [ ] API 参考文档
- [ ] 风格指南/最佳实践
- [ ] 迁移指南（如适用）
- [ ] 生态系统工具文档

**保存位置：** `reference.md`

### 2.2 搜索最佳实践

对每个模块进行网络搜索，收集最佳实践：

| 搜索主题  | 搜索关键词示例                                                |
| ----- | ------------------------------------------------------ |
| 项目结构  | `"Vue 3 project structure best practices 2026"`        |
| 网络请求  | `"Vue 3 axios best practices API layer architecture"`  |
| 数据持久化 | `"Vue 3 localStorage sessionStorage data persistence"` |
| 代码注释  | `"Vue TypeScript JSDoc comment conventions"`           |
| 测试工具  | `"Vue Test Utils Vitest best practices"`               |

**资料筛选原则：**

1. 优先官方文档和 GitHub 仓库
2. 选择 2024-2026 年的最新实践
3. 关注 Vue 3 + TypeScript + Composition API 方案
4. 记录来源链接确保可追溯

---

## 阶段三：原始资料整理

### 3.1 创建原始资料文档

将搜索到的资料整理为 Markdown 文档保存到 `raw/` 目录：

**命名规范：**

```
raw/
├── {module}-best-practices.md    # 最佳实践
├── {module}-conventions.md       # 规范约定
└── README.md                      # 索引说明
```

**文档模板：**

```markdown
# {模块名称}最佳实践（原始资料）

> 来源：{来源链接}
> 收集日期：{日期}

---

## 1. {主题}

{内容摘要}
```

## 2. {主题}

...

---

## 参考链接

1. [{标题}]({链接})
   
   ```
   
   ```

### 3.2 本轮工作产出的原始资料

| 文件                                    | 内容                   | 来源数量 |
| ------------------------------------- | -------------------- | ---- |
| `project-structure-best-practices.md` | Vue 项目结构、目录组织、命名规范   | 5+   |
| `api-layer-best-practices.md`         | Axios 封装、拦截器、错误处理    | 10+  |
| `data-persistence-best-practices.md`  | Storage、Pinia 持久化、加密 | 10+  |
| `jsdoc-comment-conventions.md`        | JSDoc、组件文档化、类型注释     | 8+   |

---

## 阶段四：Skill 文档生成

### 4.1 Skill 文档结构

将原始资料整理为标准化的 Skill 文档：

```
skills/
├── {skill-name}/
│   └── SKILL.md          # Skill 主文档
```

**SKILL.md 模板结构：**

```markdown
---
name: {skill-id}
description: {触发条件和用途说明}
---

# {标题}

## 概述
{简要说明}

## 核心原则
{1. ...}
{2. ...}

## 详细规范
{具体实现指南}

## 配置示例
{代码示例}

## 最佳实践与反模式
{✅ 推荐做法}
{❌ 避免做法}

## 参考资源
{链接列表}
```

### 4.2 本轮工作产出的 Skill 文档

| Skill                    | 触发条件           | 主要内容                         |
| ------------------------ | -------------- | ---------------------------- |
| `vue-project-structure`  | 项目结构、目录组织、命名规范 | 三种规模项目结构、命名约定、路径别名           |
| `vue-api-layer`          | 网络请求封装、API 层设计 | Axios 配置、拦截器、错误处理、Composable |
| `vue-data-persistence`   | 数据持久化、状态保存     | Storage 封装、Pinia 持久化、加密、同步   |
| `vue-code-documentation` | 代码注释、文档规范      | JSDoc、组件文档化、Props/Emits 注释   |

### 4.3 Skill 文档编写规范

**Frontmatter 要求：**

- `name`: 小写字母，连字符分隔，唯一标识
- `description`: 
  - 说明 Skill 的功能
  - 明确触发条件（"当用户询问...时触发"）
  - 可以适度"pushy"以提高触发率

**内容组织：**

1. 先讲"为什么"，再讲"怎么做"
2. 提供完整的可运行代码示例
3. 包含 TypeScript 类型定义
4. 区分"必须"和"推荐"
5. 列出参考资源便于追溯

---

## 最终产出清单

完成本工作流后，项目应包含以下文件：

```
base_vue/
├── raw/                                    # 原始资料
│   ├── project-structure-best-practices.md
│   ├── api-layer-best-practices.md
│   ├── data-persistence-best-practices.md
│   └── jsdoc-comment-conventions.md
├── skills/                                 # Skill 文档
│   ├── vue-project-structure/SKILL.md
│   ├── vue-api-layer/SKILL.md
│   ├── vue-data-persistence/SKILL.md
│   └── vue-code-documentation/SKILL.md
├── reference.md                            # 官方文档参考
└── workflow.md                             # 本工作流文档
```

---

## 复用指南

### 场景：创建新的 Vue 模板工程

```bash
# 1. 创建项目目录
mkdir new-vue-project && cd new-vue-project

# 2. 创建目录结构
mkdir -p raw skills

# 3. 复制本 workflow.md 作为参考
cp ../base_vue/workflow.md .

# 4. 按阶段执行工作流
# - 根据需求调整模块清单
# - 搜索最新资料
# - 创建 raw/ 文档
# - 创建 skills/ 文档
```

### 场景：适配其他框架（React/Svelte）

只需调整：

1. **阶段一**：将 Vue 相关模块替换为目标框架模块
2. **阶段二**：搜索关键词替换为 `"React..."` / `"Svelte..."`
3. **阶段四**：Skill 名称和内容适配目标框架

工作流结构保持不变。

---

## 工具与资源

### 推荐的搜索策略

| 目的    | 搜索技巧                            |
| ----- | ------------------------------- |
| 官方文档  | `{框架名} official documentation`  |
| 最佳实践  | `{框架名} best practices 2026`     |
| 企业级方案 | `{框架名} enterprise architecture` |
| 具体技术  | `{技术} {框架名} example`            |

### 文档生成工具

- **TypeDoc**: TypeScript 文档生成
- **Vue Styleguidist**: Vue 组件文档
- **VitePress**: 静态文档站点

---

## 经验教训

### 本轮工作中的发现

1. **Vue 3 生态系统已成熟**：2026 年的最佳实践已围绕 Composition API + `<script setup>` + TypeScript 标准化

2. **Vite 已取代 Vue CLI**：新项目应使用 Vite 作为构建工具

3. **Pinia 完全取代 Vuex**：Pinia 是官方推荐的状态管理方案

4. **Vitest 优于 Jest**：与 Vite 共享配置，速度更快

5. **Skill 描述需要明确触发条件**：描述中应包含"当用户询问...时触发使用"

### 避免的陷阱

- ❌ 不要直接复制粘贴网络代码，要经过筛选和适配
- ❌ 不要忽略 TypeScript 严格模式配置
- ❌ 不要在组件中直接使用 axios（应通过服务层）
- ❌ 不要混合 composables 和 utils（职责分离）

---

## 附录：检查清单

创建 Vue 基础模板工程时使用此清单：

### 文档创建

- [ ] `reference.md` - 官方文档链接
- [ ] `raw/` - 原始资料（每个模块一个文件）
- [ ] `skills/` - Skill 文档（每个规范一个 Skill）
- [ ] `workflow.md` - 本工作流文档

### Skill 内容

- [ ] 包含 Frontmatter (name, description)
- [ ] 有清晰的触发条件说明
- [ ] 提供完整代码示例
- [ ] 包含 TypeScript 类型
- [ ] 区分推荐/不推荐做法
- [ ] 列出参考资源

### 质量检查

- [ ] 所有链接可访问
- [ ] 代码示例可运行
- [ ] TypeScript 类型正确
- [ ] 命名规范一致
- [ ] 文档结构清晰

---

*本文档记录了 base_vue 项目的完整创建过程，供后续项目复用参考。*
