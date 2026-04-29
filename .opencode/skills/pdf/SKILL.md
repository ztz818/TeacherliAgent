---
name: pdf
version: 1.0.0
updated: 2026-04-29
description: PDF 文件处理工具。当用户需要读取、提取、合并、拆分、创建 PDF 时使用。注意：扫描件 PDF 必须使用 deepseek-ocr skill。
---

# PDF 处理工具

## 环境要求

**Python 依赖**（已在 `pyproject.toml` 中声明）：
- `pypdf` - PDF 合并/拆分
- `pdfplumber` - 文本和表格提取
- `reportlab` - PDF 创建

**安装方式**：
```bash
# 在项目根目录执行
cd /workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent
UV_CACHE_DIR=.uv_cache uv pip install -e .
```

**系统工具**：无

---

## 使用场景

### 直接调用
用户明确要求处理 PDF 文件时。

### 被其他 Skill 调用
- `audit-workspace-organizer`：批量文档整理时

### 何时不使用
- ❌ 扫描件 PDF → 使用 `deepseek-ocr` skill
- ❌ 图片转 PDF → 使用 `reportlab` 或其他工具

---

## 输出格式

**提取内容时**：
- 输出格式：Markdown（带行号锚点）
- 文件命名：`原文件名.md`
- 编码：UTF-8

**元数据头**（必须添加）：
```yaml
---
原始文件: 文档.pdf
文件哈希: sha256:abc123...
提取时间: 2026-04-29 10:30:00
总页数: 10
---
```

**行号锚点**（必须添加）：
- 每行内容前添加行号标记：`<a id="L1"></a>`
- 支持引用跳转：`[查看原文](./文档.md#L45)`
- 支持范围引用：`[查看原文](./文档.md#L45-L52)`

---

## 读取内容（带行号锚点）

```python
from pypdf import PdfReader
from pathlib import Path
import hashlib

def extract_pdf_with_anchors(pdf_path: str, output_path: str = None):
    """提取 PDF 内容并添加行号锚点"""
    path = Path(pdf_path)
    reader = PdfReader(path)
    
    # 计算文件哈希
    file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    
    # 提取文本
    lines = []
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if text:
            lines.extend(text.split('\n'))
    
    # 生成带行号锚点的 Markdown
    from datetime import datetime
    
    md_content = f"""---
原始文件: {path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
总页数: {len(reader.pages)}
---

"""
    
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    # 保存
    if output_path is None:
        output_path = path.with_suffix('.md')
    
    Path(output_path).write_text(md_content, encoding='utf-8')
    return output_path
```

## 提取表格

```python
import pdfplumber

with pdfplumber.open("文档.pdf") as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()
        for table in tables:
            print(table)
```

## 合并 PDF

```python
from pypdf import PdfWriter, PdfReader

writer = PdfWriter()
for pdf_file in ["文档1.pdf", "文档2.pdf"]:
    reader = PdfReader(pdf_file)
    for page in reader.pages:
        writer.add_page(page)

with open("合并后.pdf", "wb") as output:
    writer.write(output)
```

## 拆分 PDF

```python
reader = PdfReader("输入.pdf")
for i, page in enumerate(reader.pages):
    writer = PdfWriter()
    writer.add_page(page)
    with open(f"第{i+1}页.pdf", "wb") as output:
        writer.write(output)
```

## 扫描件 OCR

**重要**：扫描件必须使用 `deepseek-ocr` skill。

**判断是否需要 OCR**：
```python
import pdfplumber

with pdfplumber.open("文档.pdf") as pdf:
    text = pdf.pages[0].extract_text()
    
    if not text or len(text.strip()) < 50:
        # 需要 OCR，调用 deepseek-ocr skill
        print("这是扫描件，使用 deepseek-ocr skill")
    else:
        print("可以直接提取文本")
```

## 创建 PDF

```python
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

c = canvas.Canvas("报告.pdf", pagesize=letter)
width, height = letter

c.drawString(100, height - 100, "审计报告")
c.drawString(100, height - 120, "这是报告内容")

c.save()
```

## 工具选择

| 任务 | 工具 |
|------|------|
| 提取文本 | pdfplumber |
| 提取表格 | pdfplumber |
| 合并/拆分 | pypdf |
| 创建 PDF | reportlab |
| 扫描件 OCR | deepseek-ocr |
