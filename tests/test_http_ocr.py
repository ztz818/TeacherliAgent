#!/usr/bin/env python3
"""
通过网络 HTTP 请求测试 OCR 服务
"""
import base64
import requests
from pathlib import Path

# 测试 PDF
pdf_path = Path("drafts/崇仁县国有资产运营有限公司/2021年审计财报(b000).pdf")

# 读取 PDF 并编码
with open(pdf_path, 'rb') as f:
    pdf_bytes = f.read()

print(f"PDF 文件: {pdf_path}")
print(f"文件大小: {len(pdf_bytes) / 1024 / 1024:.2f} MB")

# 创建输出目录
output_dir = Path("drafts/ocr_output")
output_dir.mkdir(exist_ok=True)

# 发送 HTTP 请求
print(f"\n发送 OCR 请求到 http://localhost:18000/ocr/pdf ...")

response = requests.post(
    "http://localhost:18000/ocr/pdf",
    json={
        "pdf_path": str(pdf_path.absolute()),
        "output_dir": str(output_dir.absolute()),
        "extract_images": False,
        "dpi": 144
    },
    timeout=600
)

print(f"状态码: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    print(f"\n✓ OCR 成功!")
    print(f"  页数: {result.get('num_pages')}")
    print(f"  耗时: {result.get('duration'):.2f}s")
    print(f"  输出文件: {result.get('markdown_file')}")
    
    # 读取输出文件
    md_file = result.get('markdown_file')
    if md_file and Path(md_file).exists():
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"  内容长度: {len(content)} 字符")
        print(f"\n前 500 字符:\n{content[:500]}")
else:
    print(f"\n✗ OCR 失败")
    print(f"响应: {response.text}")
