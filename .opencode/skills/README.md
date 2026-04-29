# Skills 索引

**更新时间**：2026-04-29  
**Skills 总数**：7

---

## Skills 分类

### 工具型 Skills（文件处理）

| Skill | 版本 | 用途 | 依赖 |
|-------|------|------|------|
| [pdf](pdf/SKILL.md) | 1.0.0 | PDF 文件处理（读取、提取、合并、拆分、创建） | pypdf, pdfplumber, reportlab |
| [xlsx](xlsx/SKILL.md) | 1.0.0 | Excel 表格处理（读取、编辑、创建、数据分析） | pandas, openpyxl |
| [docx](docx/SKILL.md) | 1.0.0 | Word 文档处理（读取、编辑、创建） | python-docx |
| [pptx](pptx/SKILL.md) | 1.0.0 | PPT 演示文稿处理（读取、编辑、创建） | python-pptx, markitdown |

### 服务型 Skills

| Skill | 版本 | 用途 | 服务地址 |
|-------|------|------|---------|
| [deepseek-ocr](deepseek-ocr/SKILL.md) | 1.0.0 | OCR 文字识别（PDF、扫描件、图片） | http://127.0.0.1:18000 |

### 编排型 Skills

| Skill | 版本 | 用途 | 调用的 Skills |
|-------|------|------|--------------|
| [audit-workspace-organizer](audit-workspace-organizer/SKILL.md) | 1.0.0 | 文档整理和索引工具 | pdf, xlsx, docx, pptx, deepseek-ocr |

### 业务型 Skills

| Skill | 版本 | 用途 | 扩展资源 |
|-------|------|------|---------|
| [project-audit](project-audit/SKILL.md) | 1.0.0 | 通用项目审计工具 | knowledge/, workflow/, templates/ |

---

## Skills 调用关系

```
audit-workspace-organizer
├── pdf
├── xlsx
├── docx
├── pptx
└── deepseek-ocr

pdf
└── deepseek-ocr (备用，当文本提取失败时)
```

---

## 快速查找

### 按文件类型

- **PDF 文件** → `pdf` (可提取文本) 或 `deepseek-ocr` (扫描件)
- **Excel 文件** → `xlsx`
- **Word 文件** → `docx`
- **PPT 文件** → `pptx`
- **图片文件** → `deepseek-ocr`

### 按任务类型

- **整理大量文档** → `audit-workspace-organizer`
- **项目审计分析** → `project-audit`
- **OCR 识别** → `deepseek-ocr`
- **单个文件处理** → 对应的文件处理 skill

---

## 环境要求

### Python 依赖

所有 Python 依赖已在 `pyproject.toml` 中声明，安装方式：

```bash
cd /workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent
UV_CACHE_DIR=.uv_cache uv pip install -e .
```

### 外部服务

- **OCR 服务**：`http://127.0.0.1:18000`（需单独启动）

### 系统工具（可选）

- `soffice` (LibreOffice) - 用于文档格式转换
- `pandoc` - 用于文档格式转换

注意：系统工具非必需，仅在需要格式转换时使用。

---

## 输出格式约定

所有文档处理 skills 统一输出格式：

- **格式**：Markdown
- **文件名**：`原文件名.md`
- **编码**：UTF-8
- **元数据**：建议添加 YAML frontmatter

示例：
```yaml
---
原始文件: 文档.pdf
提取时间: 2026-04-29 10:30:00
页数: 10
---
```

---

## 设计原则

### 1. 环境隔离
所有依赖安装在项目内 `.venv/`，不依赖全局环境。

### 2. AI 友好
- 明确的触发条件（何时使用）
- 明确的排除条件（何时不使用）
- 完整的代码示例
- 清晰的输出格式

### 3. 可扩展性
- `project-audit` 支持添加行业知识库（`knowledge/`）
- 支持添加详细工作流程（`workflow/`）
- 支持添加报告模板（`templates/`）

### 4. 单一职责
每个 skill 专注一个领域，通过组合实现复杂功能。

---

## 版本管理

所有 skills 遵循语义化版本：`主版本.次版本.修订版本`

- **主版本**：不兼容的 API 变更
- **次版本**：向下兼容的功能新增
- **修订版本**：向下兼容的问题修正

---

## 贡献指南

### 添加新 Skill

1. 在 `.codebuddy/skills/` 下创建新目录
2. 创建 `SKILL.md`，包含：
   - YAML frontmatter（name, version, updated, description）
   - 使用场景（直接调用、被调用、何时不使用）
   - 环境要求
   - 输出格式
   - 代码示例
3. 更新本索引文件

### 修改现有 Skill

1. 修改对应的 `SKILL.md`
2. 更新 `version` 和 `updated` 字段
3. 更新本索引文件（如有必要）

---

## 相关文档

- **项目约束**：`/workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent/AGENTS.md`
- **Skills 盘点报告**：`/workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent/drafts/260429_01_skills盘点报告.md`
