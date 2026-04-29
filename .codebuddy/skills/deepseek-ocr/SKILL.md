---
name: deepseek-ocr
version: 1.0.0
updated: 2026-04-29
description: OCR 文字识别工具。当用户需要从 PDF、扫描件或图片中提取文字时使用。直接调用 OCR 服务接口，返回 Markdown 格式文本。
---

# DeepSeek-OCR

从 PDF、扫描件、图片中提取文字，返回 Markdown 格式。

## 使用场景

### 直接调用
- 用户明确要求 OCR 识别时
- 处理扫描件 PDF、图片文件时

### 被其他 Skill 调用
- `pdf`：当 PDF 文本提取失败时（扫描件）
- `audit-workspace-organizer`：批量处理扫描件时

### 何时不使用
- ❌ 可以直接提取文本的 PDF → 使用 `pdf` skill
- ❌ 原生 Word/Excel/PPT 文档 → 使用对应的 skill

---

## 输出格式

**OCR 结果**：
- 输出格式：Markdown（带行号锚点）
- 文件命名：`原文件名.md`
- 编码：UTF-8

**元数据头**（必须添加）：
```yaml
---
原始文件: document.pdf
文件哈希: sha256:abc123...
OCR 时间: 2026-04-29 10:30:00
页数: 5
---
```

**行号锚点**（必须添加）：
- 每行内容前添加行号标记：`<a id="L1"></a>`
- 支持引用跳转：`[查看原文](./document.md#L45)`

---

## OCR 服务接口

**服务地址**：`http://127.0.0.1:18000`

**健康检查**：
```bash
curl http://127.0.0.1:18000/health
# 返回: {"status": "healthy", "gpu_available": true}
```

### 接口 1：图片 OCR

**端点**：`POST /ocr/image/upload`

**参数**：
- `file`：图片文件（`.png`, `.jpg`, `.jpeg`）
- `prompt`：固定值 `<image>\n<|grounding|>Convert the document to markdown.`

**返回**：
```json
{
  "success": true,
  "content": "# 识别的 Markdown 内容\n\n...",
  "num_pages": 1
}
```

**示例**：
```python
import requests

with open("image.png", "rb") as f:
    response = requests.post(
        "http://127.0.0.1:18000/ocr/image/upload",
        files={"file": f},
        data={"prompt": "<image>\n<|grounding|>Convert the document to markdown."}
    )
result = response.json()
markdown_text = result["content"]
```

### 接口 2：PDF 批量 OCR

**端点**：`POST /ocr/pdf/upload/batch`

**参数**：
- `files`：多个 PDF 文件（可一次传多个）
- `dpi`：分辨率，默认 `144`
- `prompt`：固定值 `<image>\n<|grounding|>Convert the document to markdown.`

**返回**：
```json
{
  "success": true,
  "duration": 12.34,
  "results": [
    {
      "content": "# 第一个 PDF 的 Markdown\n\n...",
      "num_pages": 5
    },
    {
      "content": "# 第二个 PDF 的 Markdown\n\n...",
      "num_pages": 3
    }
  ]
}
```

**示例**：
```python
import requests

files = [
    ("files", ("doc1.pdf", open("doc1.pdf", "rb"), "application/pdf")),
    ("files", ("doc2.pdf", open("doc2.pdf", "rb"), "application/pdf"))
]

response = requests.post(
    "http://127.0.0.1:18000/ocr/pdf/upload/batch",
    files=files,
    data={
        "dpi": "144",
        "prompt": "<image>\n<|grounding|>Convert the document to markdown."
    }
)

result = response.json()
for item in result["results"]:
    print(item["content"])
```

## 使用方法

### 单个文件 OCR

```python
from pathlib import Path
import requests

def ocr_file(file_path: str) -> str:
    """OCR 单个文件，返回 Markdown 文本"""
    path = Path(file_path)
    url = "http://127.0.0.1:18000"
    prompt = "<image>\n<|grounding|>Convert the document to markdown."
    
    with open(path, "rb") as f:
        if path.suffix.lower() == ".pdf":
            files = [("files", (path.name, f, "application/pdf"))]
            resp = requests.post(
                f"{url}/ocr/pdf/upload/batch",
                files=files,
                data={"dpi": "144", "prompt": prompt}
            )
            return resp.json()["results"][0]["content"]
        else:
            resp = requests.post(
                f"{url}/ocr/image/upload",
                files={"file": f},
                data={"prompt": prompt}
            )
            return resp.json()["content"]

# 使用
markdown = ocr_file("document.pdf")
Path("document.md").write_text(markdown, encoding="utf-8")
```

### 批量处理目录

```python
from pathlib import Path
import requests

def ocr_directory(dir_path: str, batch_size: int = 5):
    """批量 OCR 目录下所有 PDF"""
    directory = Path(dir_path)
    pdfs = list(directory.rglob("*.pdf"))
    url = "http://127.0.0.1:18000/ocr/pdf/upload/batch"
    prompt = "<image>\n<|grounding|>Convert the document to markdown."
    
    for i in range(0, len(pdfs), batch_size):
        batch = pdfs[i:i+batch_size]
        files = []
        handles = []
        
        for pdf in batch:
            h = open(pdf, "rb")
            handles.append(h)
            files.append(("files", (pdf.name, h, "application/pdf")))
        
        try:
            resp = requests.post(url, files=files, data={"dpi": "144", "prompt": prompt})
            results = resp.json()["results"]
            
            for pdf, result in zip(batch, results):
                md_path = pdf.with_suffix(".md")
                md_path.write_text(result["content"], encoding="utf-8")
                print(f"✓ {pdf.name}")
        finally:
            for h in handles:
                h.close()

# 使用
ocr_directory("./documents")
```

## 输出格式

OCR 返回的 Markdown 包含：
- 文档标题和章节结构
- 表格（Markdown 表格格式）
- 文本内容（保留段落结构）

**建议添加元数据头**：
```python
from pathlib import Path
import hashlib
from datetime import datetime

def save_with_metadata(file_path: Path, markdown: str):
    """保存时添加元数据和行号锚点"""
    md_path = file_path.with_suffix('.md')
    
    # 计算文件哈希
    file_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
    
    # 添加元数据头
    content = f"""---
原始文件: {file_path.name}
文件哈希: sha256:{file_hash}
OCR 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

"""
    
    # 添加行号锚点
    lines = markdown.split('\n')
    for i, line in enumerate(lines, 1):
        content += f'<a id="L{i}"></a>{line}\n'
    
    md_path.write_text(content, encoding='utf-8')
```

## 注意事项

1. **服务必须运行**：调用前确保 OCR 服务在 `http://127.0.0.1:18000` 可访问
2. **批量处理更快**：多个 PDF 合并成一个请求，减少网络开销
3. **文件句柄管理**：批量处理时记得关闭文件句柄
4. **超时设置**：大文件可能需要较长时间，建议设置 `timeout` 参数
5. **错误处理**：接口可能返回 `success: false`，需检查 `error` 字段

## 常见问题

**Q: 服务不可用怎么办？**
A: 检查服务是否启动，或联系管理员。

**Q: 批量处理时某个文件失败？**
A: 整个批次会失败。建议捕获异常后单独重试失败的文件。

**Q: 如何提高识别准确率？**
A: 提高 `dpi` 参数（如 `200` 或 `300`），但会增加处理时间。
