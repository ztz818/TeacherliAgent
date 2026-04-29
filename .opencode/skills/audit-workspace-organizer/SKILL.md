---
name: audit-workspace-organizer
version: 1.0.0
updated: 2026-04-29
description: 文档整理和索引工具。当用户提到"整理文档"、"整理资料"、"文档太乱"、"建立索引"时使用。适用于审计资料、项目文档等需要系统化整理的文档集合。
---

# 文档整理工具

## 使用场景

### 直接调用
- 用户明确要求整理文档、建立索引时
- 面对大量混乱的文档需要系统化整理时

### 何时不使用
- ❌ 只有单个文件 → 直接用对应的文件处理 skill
- ❌ 文档已经很整齐 → 不需要整理

---

## 输出格式

**整理结果**：
- 每个文档旁边生成同名 `.md` 文件
- 根目录生成 `00_索引.md`
- 保留所有原始文件（不修改、不移动、不删除）

**索引文件格式**：
```markdown
# 文档整理索引

**整理时间**：2026-04-29  
**成功转换**：121 个  
**转换失败**：2 个

## 文件清单

### 子目录A/
- ✓ [文档1.pdf](子目录A/文档1.md)
- ✓ [文档2.xlsx](子目录A/文档2.md)

### 子目录B/
- ✓ [报告.docx](子目录B/报告.md)
- ✗ 损坏文件.pdf - 转换失败：文件损坏
```

---

## 核心原则

1. **原地生成 md**：每个文档旁边生成同名 `.md` 文件
2. **保留原件**：不修改、移动或删除原始文件
3. **生成索引**：根目录生成 `00_索引.md`

## 文件处理策略

### PDF 文档
1. 先用 `pdfplumber` 提取文本
2. 如果提取失败（文本为空或乱码），用 `deepseek-ocr` skill

**判断是否需要 OCR**：
```python
import re

def needs_ocr(text: str) -> bool:
    if not text or len(text.strip()) < 50:
        return True
    
    # 统计连续词汇
    chinese_words = re.findall(r'[\u4e00-\u9fff]{3,}', text)
    english_words = re.findall(r'[a-zA-Z]{4,}', text)
    valid_words = chinese_words + english_words
    
    if len(valid_words) < 10:
        return True
    
    # 有效文本密度
    valid_len = sum(len(w) for w in valid_words)
    if valid_len / len(text.strip()) < 0.2:
        return True
    
    return False
```

### Word/Excel/PPT
调用对应 skill（`docx`、`xlsx`、`pptx`）

### 图片文件
直接用 `deepseek-ocr` skill

### 压缩包
先解压，再处理内部文件

## 输出结构

```
原始目录/
├── 00_索引.md              # 总索引
├── 子目录A/
│   ├── 文档1.pdf
│   ├── 文档1.md           # 新增
│   ├── 文档2.xlsx
│   └── 文档2.md           # 新增
└── 子目录B/
    ├── 报告.docx
    └── 报告.md            # 新增
```

## 索引格式

```markdown
# 文档整理索引

**整理时间**：2026-04-27  
**成功转换**：121 个  
**转换失败**：2 个

## 文件清单

### 子目录A/
- ✓ [文档1.pdf](子目录A/文档1.md)
- ✓ [文档2.xlsx](子目录A/文档2.md)

### 子目录B/
- ✓ [报告.docx](子目录B/报告.md)
- ✗ 损坏文件.pdf - 转换失败：文件损坏
```

## Skill 调用清单

| 文件类型 | 优先 Skill | 备用 Skill |
|---------|-----------|-----------|
| `.pdf` | `pdf` | `deepseek-ocr` |
| `.docx` | `docx` | - |
| `.xlsx` | `xlsx` | - |
| `.pptx` | `pptx` | - |
| `.jpg/.png` | `deepseek-ocr` | - |
