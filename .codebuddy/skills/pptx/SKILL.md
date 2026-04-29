---
name: pptx
version: 1.0.0
updated: 2026-04-29
description: PPT 演示文稿处理工具。当用户需要创建、读取、编辑 PPT 文件（.pptx）时使用。
---

# PPT 处理工具

## 环境要求

**Python 依赖**（已在 `pyproject.toml` 中声明）：
- `python-pptx` - PPT 文件读写
- `markitdown` - PPT 内容提取

**安装方式**：
```bash
# 在项目根目录执行
cd /workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent
UV_CACHE_DIR=.uv_cache uv pip install -e .
```

**系统工具**（可选）：
- `soffice` (LibreOffice) - 用于格式转换（pptx → pdf）

注意：系统工具非必需，仅在需要格式转换时使用。

---

## 使用场景

### 直接调用
用户明确要求处理 PPT 文件时。

### 被其他 Skill 调用
- `audit-workspace-organizer`：批量文档整理时

### 何时不使用
- ❌ 扫描版 PPT → 先转 PDF，再用 `deepseek-ocr` skill
- ❌ 只需要查看内容 → 使用 `markitdown` 直接提取

---

## 输出格式

**提取内容时**：
- 输出格式：Markdown
- 文件命名：`原文件名.md`
- 编码：UTF-8

**元数据头**（建议添加）：
```yaml
---
原始文件: 演示文稿.pptx
提取时间: 2026-04-29 10:30:00
幻灯片数: 20
---
```

---

## 读取内容

```bash
# 提取文本
python -m markitdown 演示文稿.pptx
```

## 创建演示文稿

```python
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()

# 添加标题页
slide = prs.slides.add_slide(prs.slide_layouts[0])
slide.shapes.title.text = "审计报告"
slide.placeholders[1].text = "2024年度"

# 添加内容页
slide = prs.slides.add_slide(prs.slide_layouts[1])
slide.shapes.title.text = "主要发现"
tf = slide.placeholders[1].text_frame
tf.text = "发现 1"
p = tf.add_paragraph()
p.text = "发现 2"

# 添加图片
slide = prs.slides.add_slide(prs.slide_layouts[5])
slide.shapes.add_picture('图表.png', Inches(1), Inches(1), width=Inches(5))

prs.save('报告.pptx')
```

## 添加表格

```python
from pptx.util import Inches

slide = prs.slides.add_slide(prs.slide_layouts[5])
rows, cols = 4, 3
table = slide.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(8), Inches(3)).table

# 填充数据
table.cell(0, 0).text = '项目'
table.cell(0, 1).text = '金额'
table.cell(0, 2).text = '占比'
```

## 转换格式

```bash
# 转 PDF
soffice --headless --convert-to pdf 演示文稿.pptx

# 转图片（先转 PDF）
pdftoppm -jpeg -r 150 演示文稿.pdf 页面
```

## 工具选择

| 任务 | 工具 |
|------|------|
| 读取内容 | markitdown |
| 创建/编辑 | python-pptx |
| 转换格式 | soffice |
