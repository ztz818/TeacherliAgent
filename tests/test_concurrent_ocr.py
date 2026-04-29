#!/usr/bin/env python3
"""
测试 OCR 服务并发处理多个 PDF
"""
import time
import requests
import concurrent.futures
from pathlib import Path

# 获取所有 PDF 文件
pdf_dir = Path("drafts/崇仁县国有资产运营有限公司")
pdf_files = list(pdf_dir.glob("*.pdf"))[:5]  # 先测试 5 个

print(f"找到 {len(pdf_files)} 个 PDF 文件")
for pdf in pdf_files:
    print(f"  - {pdf.name} ({pdf.stat().st_size / 1024 / 1024:.2f} MB)")

def process_pdf(pdf_path):
    """处理单个 PDF"""
    start = time.time()
    try:
        response = requests.post(
            "http://localhost:18000/ocr/pdf",
            json={
                "pdf_path": str(pdf_path.absolute()),
                "dpi": 144
            },
            timeout=600
        )
        elapsed = time.time() - start
        
        if response.status_code == 200:
            result = response.json()
            return {
                "file": pdf_path.name,
                "success": True,
                "pages": result.get("num_pages"),
                "duration": result.get("duration"),
                "total_time": elapsed,
                "content_length": len(result.get("content", ""))
            }
        else:
            return {
                "file": pdf_path.name,
                "success": False,
                "error": response.text,
                "total_time": elapsed
            }
    except Exception as e:
        elapsed = time.time() - start
        return {
            "file": pdf_path.name,
            "success": False,
            "error": str(e),
            "total_time": elapsed
        }

# 测试 1：串行处理
print("\n" + "=" * 60)
print("测试 1：串行处理（一个接一个）")
print("=" * 60)
serial_start = time.time()
serial_results = []
for pdf in pdf_files:
    print(f"\n处理: {pdf.name}")
    result = process_pdf(pdf)
    serial_results.append(result)
    if result["success"]:
        print(f"  ✓ 成功: {result['pages']} 页, {result['duration']:.2f}s")
    else:
        print(f"  ✗ 失败: {result['error'][:100]}")
serial_total = time.time() - serial_start

# 测试 2：并发处理（2 个并发）
print("\n" + "=" * 60)
print("测试 2：并发处理（2 个并发）")
print("=" * 60)
concurrent_start = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
    concurrent_results = list(executor.map(process_pdf, pdf_files))
concurrent_total = time.time() - concurrent_start

# 总结
print("\n" + "=" * 60)
print("测试总结")
print("=" * 60)

print(f"\n串行处理:")
print(f"  总耗时: {serial_total:.2f}s")
success_count = sum(1 for r in serial_results if r["success"])
print(f"  成功: {success_count}/{len(serial_results)}")

print(f"\n并发处理 (2 并发):")
print(f"  总耗时: {concurrent_total:.2f}s")
success_count = sum(1 for r in concurrent_results if r["success"])
print(f"  成功: {success_count}/{len(concurrent_results)}")

print(f"\n加速比: {serial_total / concurrent_total:.2f}x")

print("\n详细结果:")
for i, result in enumerate(concurrent_results, 1):
    if result["success"]:
        print(f"  {i}. {result['file']}: ✓ {result['pages']}页, {result['duration']:.2f}s")
    else:
        print(f"  {i}. {result['file']}: ✗ {result['error'][:50]}")
