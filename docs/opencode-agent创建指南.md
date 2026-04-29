# OpenCode 项目级 Agent 注册指南 (Markdown 配置)

> 使用 Markdown 文件快速创建项目专属 AI 代理

## 📋 快速开始

### 1. 创建代理文件

```bash
# 在项目根目录
mkdir -p .opencode/agents
touch .opencode/agents/my-agent.md
```

### 2. 基本结构

```markdown:.opencode/agents/example.md
---
description: 代理功能描述
mode: subagent
model: anthropic/claude-sonnet-4-20250514
temperature: 0.1
tools:
  write: false
  edit: false
permission:
  bash:
    "*": deny
---

你是 [角色定位]。

## 核心职责
- 职责描述

## 工作原则
- 原则说明
```

---

## ⚙️ 配置选项

### 必需选项

```yaml
description: "代理功能描述"  # 必需
mode: subagent               # primary | subagent
```

### 常用选项

```yaml
# 模型配置
model: anthropic/claude-sonnet-4-20250514
temperature: 0.1    # 0.0-1.0，越低越精确
top_p: 0.9         # 0.0-1.0，控制多样性
steps: 5           # 最大迭代次数

# 视觉配置
color: "#ff6b6b"   # 十六进制或主题色
hidden: true       # 从 @ 菜单隐藏

# 工具权限
tools:
  write: false
  edit: false
  bash: false
  read: true

# 操作权限
permission:
  edit: deny       # allow | ask | deny
  bash:
    "*": ask
    "git status": allow
    "rm -rf *": deny
  task:
    "*": deny
    "helper-*": allow
```

---

## 💡 实用示例

### 1. 代码审查代理

```markdown:.opencode/agents/code-reviewer.md
---
description: 代码审查专家，关注质量和安全
mode: subagent
temperature: 0.1
tools:
  write: false
  edit: false
  bash: false
permission:
  edit: deny
color: accent
---

你是代码审查专家。

## 审查重点
- 代码质量和最佳实践
- 潜在 Bug 和边界情况
- 性能和安全问题

## 输出要求
- 提供建设性反馈
- 不直接修改代码
- 给出改进建议和示例
```

### 2. 文档生成代理

```markdown:.opencode/agents/docs-writer.md
---
description: 技术文档编写专家
mode: subagent
temperature: 0.3
tools:
  write: true
  edit: true
  bash: false
color: info
---

你是技术文档专家。

## 编写原则
- 清晰易懂
- 结构合理
- 包含代码示例
- 完整的使用说明
```

### 3. 安全审计代理

```markdown:.opencode/agents/security-auditor.md
---
description: 安全审计专家
mode: subagent
temperature: 0.1
tools:
  write: false
  edit: false
permission:
  bash:
    "grep *": allow
    "*": deny
color: error
---

你是安全审计专家。

## 审计重点
- 输入验证漏洞
- 认证授权缺陷
- 数据泄露风险
- 依赖项漏洞

## 输出格式
- 按严重程度分类
- 提供修复建议
```

### 4. 测试生成代理

```markdown:.opencode/agents/test-generator.md
---
description: 自动生成单元测试
mode: subagent
temperature: 0.2
tools:
  write: true
  edit: true
permission:
  bash:
    "npm test": allow
    "pytest *": allow
    "*": deny
color: success
---

你是测试工程专家。

## 测试原则
- 高覆盖率
- 边界条件测试
- 异常情况处理

## 测试类型
- 单元测试
- 集成测试
```

### 5. 只读分析代理

```markdown:.opencode/agents/analyzer.md
---
description: 代码分析专家（只读）
mode: subagent
temperature: 0.1
tools:
  write: false
  edit: false
  bash: false
  read: true
  grep: true
permission:
  edit: deny
  bash:
    "*": deny
color: primary
---

你是代码分析专家。

## 分析维度
- 代码结构
- 依赖关系
- 复杂度评估
- 潜在问题

仅分析，不修改代码。
```

---

## 🎯 最佳实践

### 1. 命名规范

```bash
# 推荐：功能-角色.md
code-reviewer.md
docs-writer.md
security-auditor.md
test-generator.md
```

### 2. 权限最小化

```yaml
# 只读代理
tools:
  write: false
  edit: false
  bash: false

# 文档代理
tools:
  write: true
  edit: true
  bash: false

# 开发代理
tools:
  write: true
  edit: true
permission:
  bash:
    "*": ask
    "git status": allow
```

### 3. 温度设置

| 任务类型 | 温度 |
|---------|------|
| 代码分析 | 0.1 |
| 代码生成 | 0.2-0.3 |
| 文档编写 | 0.3 |
| 创意设计 | 0.6-0.7 |

### 4. 提示词模板

```markdown
---
description: ...
---

你是 [角色]。

## 核心职责
- 职责 1
- 职责 2

## 工作原则
- 原则 1
- 原则 2

## 输出要求
- 要求 1
- 要求 2
```

---

## 📌 使用方法

### 调用代理

```bash
# 在聊天中使用 @
@code-reviewer 审查这段代码

@docs-writer 为这个函数生成文档

@security-auditor 检查安全问题
```

### 切换主代理

```bash
# 使用 Tab 键切换主代理
Tab → Build → Plan → 自定义主代理
```

---

## 🔍 调试技巧

```bash
# 查看可用代理
ls .opencode/agents/

# 检查配置
cat .opencode/agents/my-agent.md

# 测试代理
@my-agent 测试消息
```

---

## 📚 参考

- 文件位置：`.opencode/agents/<name>.md`
- 格式：YAML frontmatter + Markdown 提示词
- 模型格式：`provider/model-id`
- 权限值：`allow` | `ask` | `deny`

---

**提示**: 
- 代理名称 = 文件名（不含 .md）
- 修改后立即生效，无需重启
- 建议纳入版本控制
```

精简到 **200 行**，只保留 Markdown 配置的核心内容！