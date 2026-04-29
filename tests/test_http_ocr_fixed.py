#!/usr/bin/env python3
"""
通过网络 HTTP 请求测试 OCR 服务（修正版）
"""
import requests
from pathlib import Path

# 测试 PDF
pdf_path = Path("drafts/崇仁县国有资产运营有限公司/2021年审计财报(b000).pdf")

print(f"PDF 文件: {pdf_path}")
print(f"文件大小: {pdf_path.stat().st_size / 1024 / 1024:.2f} MB")

# 发送 HTTP 请求
print(f"\n发送 OCR 请求到 http://localhost:18000/ocr/pdf ...")

response = requests.post(
    "http://localhost:18000/ocr/pdf",
    json={
        "pdf_path": str(pdf_path.absolute()),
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
    print(f"  内容长度: {len(result.get('content', ''))} 字符")
    
    # 客户端自己保存文件
    output_dir = Path("drafts/ocr_output")
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / f"{pdf_path.stem}.md"
    
    output_file.write_text(result["content"], encoding="utf-8")
    print(f"  已保存到: {output_file}")
    
    # 显示前 500 字符
    print(f"\n前 500 字符:\n{result['content'][:500]}")
else:
    print(f"\n✗ OCR 失败")
    print(f"响应: {response.text}")
