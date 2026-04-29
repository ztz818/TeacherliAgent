---
name: docx
version: 1.0.0
updated: 2026-04-29
description: Word 文档处理工具。当用户需要创建、读取、编辑 Word 文档（.docx 文件）时使用。
---

# Word 文档处理工具

## 环境要求

**Python 依赖**（已在 `pyproject.toml` 中声明）：
- `python-docx` - Word 文档读写

**安装方式**：
```bash
# 在项目根目录执行
cd /workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent
UV_CACHE_DIR=.uv_cache uv pip install -e .
```

**系统工具**（可选）：
- `soffice` (LibreOffice) - 用于格式转换（docx → pdf）
- `pandoc` - 用于格式转换（docx → markdown）

注意：系统工具非必需，仅在需要格式转换时使用。

---

## 使用场景

### 直接调用
用户明确要求处理 Word 文档时。

### 被其他 Skill 调用
- `audit-workspace-organizer`：批量文档整理时

### 何时不使用
- ❌ 扫描版 Word 文档 → 先转 PDF，再用 `deepseek-ocr` skill
- ❌ 只需要纯文本 → 直接提取段落文本即可

---

## 输出格式

**提取内容时**：
- 输出格式：Markdown（带行号锚点）
- 文件命名：`原文件名.md`
- 编码：UTF-8

**元数据头**（必须添加）：
```yaml
---
原始文件: 文档.docx
文件哈希: sha256:abc123...
提取时间: 2026-04-29 10:30:00
段落数: 50
表格数: 3
---
```

**行号锚点**（必须添加）：
- 每行内容前添加行号标记：`<a id="L1"></a>`
- 支持引用跳转：`[查看原文](./文档.md#L45)`

---

## 读取内容

```python
from docx import Document

doc = Document("文档.docx")

# 提取段落
for para in doc.paragraphs:
    print(para.text)

# 提取表格
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            print(cell.text)
```

## 转换为 Markdown（带行号锚点）

```python
from docx import Document
from pathlib import Path
import hashlib
from datetime import datetime

def extract_docx_with_anchors(docx_path: str, output_path: str = None):
    """提取 Word 内容并添加行号锚点"""
    path = Path(docx_path)
    doc = Document(path)
    
    # 计算文件哈希
    file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    
    # 生成元数据头
    md_content = f"""---
原始文件: {path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
段落数: {len(doc.paragraphs)}
表格数: {len(doc.tables)}
---

"""
    
    lines = []
    
    # 提取段落
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            # 识别标题
            if para.style.name.startswith('Heading'):
                level = para.style.name[-1] if para.style.name[-1].isdigit() else '1'
                lines.append('#' * int(level) + ' ' + text)
            else:
                lines.append(text)
    
    # 提取表格
    for table in doc.tables:
        lines.append('| ' + ' | '.join(cell.text for cell in table.rows[0].cells) + ' |')
        lines.append('| ' + ' | '.join(['---'] * len(table.rows[0].cells)) + ' |')
        for row in table.rows[1:]:
            lines.append('| ' + ' | '.join(cell.text for cell in row.cells) + ' |')
        lines.append('')
    
    # 添加行号锚点
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    # 保存
    if output_path is None:
        output_path = path.with_suffix('.md')
    
    Path(output_path).write_text(md_content, encoding='utf-8')
    return output_path
```

## 创建文档

```python
from docx import Document
from docx.shared import Pt, Inches

doc = Document()

# 添加标题
doc.add_heading('审计报告', 0)

# 添加段落
doc.add_paragraph('这是报告内容。')

# 添加表格
table = doc.add_table(rows=3, cols=2)
table.cell(0, 0).text = '项目'
table.cell(0, 1).text = '金额'

# 添加图片
doc.add_picture('图表.png', width=Inches(5))

doc.save('报告.docx')
```

## 转换格式

```bash
# 转 PDF
soffice --headless --convert-to pdf 文档.docx

# 转 Markdown（使用 pandoc）
pandoc 文档.docx -o 输出.md
```

## 工具选择

| 任务 | 工具 |
|------|------|
| 读取内容 | python-docx |
| 创建/编辑 | python-docx |
| 转换格式 | soffice / pandoc |
