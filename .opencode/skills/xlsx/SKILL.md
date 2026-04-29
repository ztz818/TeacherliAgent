---
name: xlsx
version: 1.0.0
updated: 2026-04-29
description: Excel 表格处理工具。当用户需要读取、编辑、创建 Excel 文件（.xlsx, .csv），或者清理、分析表格数据时使用。
---

# Excel 表格处理工具

## 环境要求

**Python 依赖**（已在 `pyproject.toml` 中声明）：
- `pandas` - 数据分析和读写
- `openpyxl` - Excel 文件创建和编辑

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
用户明确要求处理 Excel 文件时。

### 被其他 Skill 调用
- `audit-workspace-organizer`：批量文档整理时

### 何时不使用
- ❌ 只需要简单查看数据 → 直接用 pandas 读取即可
- ❌ 需要复杂的数据分析 → 考虑使用专门的数据分析工具

---

## 输出格式

**提取内容时**：
- 输出格式：Markdown（带行号锚点）
- 文件命名：`原文件名.md`
- 编码：UTF-8

**元数据头**（必须添加）：
```yaml
---
原始文件: 财务数据.xlsx
文件哈希: sha256:abc123...
提取时间: 2026-04-29 10:30:00
工作表数量: 3
---
```

**行号锚点**（必须添加）：
- 每行内容前添加行号标记：`<a id="L1"></a>`
- 支持引用跳转：`[查看原文](./财务数据.md#L45)`

---

## 核心原则

1. **使用公式，不要硬编码**
   - ❌ `sheet['B10'] = 5000`
   - ✅ `sheet['B10'] = '=SUM(B2:B9)'`

2. **零公式错误**
   - 交付前必须检查 #REF!、#DIV/0!、#VALUE! 等错误

## 读取数据（转换为 Markdown 带行号锚点）

```python
import pandas as pd
from pathlib import Path
import hashlib
from datetime import datetime

def extract_xlsx_with_anchors(xlsx_path: str, output_path: str = None):
    """提取 Excel 内容并添加行号锚点"""
    path = Path(xlsx_path)
    
    # 计算文件哈希
    file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    
    # 读取所有工作表
    all_sheets = pd.read_excel(path, sheet_name=None)
    
    # 生成元数据头
    md_content = f"""---
原始文件: {path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
工作表数量: {len(all_sheets)}
---

"""
    
    lines = []
    
    # 转换每个工作表
    for sheet_name, df in all_sheets.items():
        lines.append(f"## {sheet_name}")
        lines.append("")
        
        # 转换为 Markdown 表格
        table_lines = df.to_markdown(index=False).split('\n')
        lines.extend(table_lines)
        lines.append("")
    
    # 添加行号锚点
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    # 保存
    if output_path is None:
        output_path = path.with_suffix('.md')
    
    Path(output_path).write_text(md_content, encoding='utf-8')
    return output_path
```

## 创建表格

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

wb = Workbook()
sheet = wb.active

# 添加数据
sheet['A1'] = '项目'
sheet['B1'] = '金额'
sheet.append(['收入', 1000])
sheet.append(['成本', 600])

# 添加公式
sheet['B4'] = '=SUM(B2:B3)'

# 格式化
sheet['A1'].font = Font(bold=True)
sheet['A1'].fill = PatternFill('solid', start_color='D5E8F0')

wb.save('财务报表.xlsx')
```

## 编辑文件

```python
from openpyxl import load_workbook

wb = load_workbook('现有文件.xlsx')
sheet = wb.active

# 修改单元格
sheet['A1'] = '新值'

# 插入/删除行列
sheet.insert_rows(2)
sheet.delete_cols(3)

wb.save('修改后.xlsx')
```

## 工具选择

| 任务 | 工具 |
|------|------|
| 数据分析 | pandas |
| 创建表格 | openpyxl |
| 编辑表格 | openpyxl |
