#!/usr/bin/env python3
"""
测试批量 PDF OCR 接口
"""
import time
import requests
from pathlib import Path

# 获取 5 个 PDF 文件
pdf_dir = Path("drafts/崇仁县国有资产运营有限公司")
pdf_files = list(pdf_dir.glob("*.pdf"))[:5]

print(f"测试 {len(pdf_files)} 个 PDF 文件:")
for pdf in pdf_files:
    print(f"  - {pdf.name} ({pdf.stat().st_size / 1024 / 1024:.2f} MB)")

# 测试批量接口
print("\n" + "=" * 60)
print("批量 OCR 测试")
print("=" * 60)

start = time.time()
response = requests.post(
    "http://localhost:18000/ocr/pdf/batch",
    json={
        "pdf_paths": [str(pdf.absolute()) for pdf in pdf_files],
        "dpi": 144
    },
    timeout=600
)
elapsed = time.time() - start

print(f"\n状态码: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    print(f"\n✓ 批量 OCR 成功!")
    print(f"  总 PDF 数: {result['total_pdfs']}")
    print(f"  总页数: {result['total_pages']}")
    print(f"  总耗时: {result['duration']:.2f}s")
    print(f"  平均每页: {result['duration'] / result['total_pages']:.2f}s")
    
    print(f"\n各 PDF 结果:")
    for i, pdf_result in enumerate(result['results'], 1):
        pdf_name = Path(pdf_result['pdf_path']).name
        print(f"  {i}. {pdf_name}: {pdf_result['num_pages']} 页, {len(pdf_result['content'])} 字符")
    
    # 保存结果
    output_dir = Path("drafts/ocr_batch_output")
    output_dir.mkdir(exist_ok=True)
    
    for pdf_result in result['results']:
        pdf_name = Path(pdf_result['pdf_path']).stem
        output_file = output_dir / f"{pdf_name}.md"
        output_file.write_text(pdf_result['content'], encoding='utf-8')
    
    print(f"\n已保存到: {output_dir}")
else:
    print(f"\n✗ 批量 OCR 失败")
    print(f"响应: {response.text}")
