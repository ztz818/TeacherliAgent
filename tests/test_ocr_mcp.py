#!/usr/bin/env python3
"""
测试 OCR MCP 服务的输入输出和稳定性
"""
import sys
import time
import json
from pathlib import Path
import requests

# 配置
OCR_SERVICE_URL = "http://localhost:18000"
TEST_PDF = "drafts/崇仁县国有资产运营有限公司/2021年审计财报(b000).pdf"
OUTPUT_DIR = Path("drafts/ocr_test_output")

def test_health():
    """测试健康检查"""
    print("=" * 60)
    print("1. 健康检查")
    print("=" * 60)
    try:
        resp = requests.get(f"{OCR_SERVICE_URL}/health", timeout=5)
        print(f"状态码: {resp.status_code}")
        print(f"响应: {resp.json()}")
        return resp.status_code == 200
    except Exception as e:
        print(f"❌ 健康检查失败: {e}")
        return False

def test_ocr_pdf():
    """测试 PDF OCR"""
    print("\n" + "=" * 60)
    print("2. PDF OCR 测试")
    print("=" * 60)
    
    pdf_path = Path(TEST_PDF)
    if not pdf_path.exists():
        print(f"❌ PDF 文件不存在: {pdf_path}")
        return False
    
    print(f"输入文件: {pdf_path}")
    print(f"文件大小: {pdf_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    # 准备请求
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    payload = {
        "pdf_path": str(pdf_path.absolute()),
        "save_markdown": True,
        "extract_images": False
    }
    
    print(f"\n请求参数:")
    print(f"  pdf_path: {payload['pdf_path']}")
    print(f"  save_markdown: {payload['save_markdown']}")
    print(f"  extract_images: {payload['extract_images']}")
    
    # 发送请求
    print(f"\n开始 OCR 处理...")
    start_time = time.time()
    
    try:
        resp = requests.post(
            f"{OCR_SERVICE_URL}/ocr/pdf",
            json=payload,
            timeout=300  # 5 分钟超时
        )
        elapsed = time.time() - start_time
        
        print(f"\n状态码: {resp.status_code}")
        print(f"耗时: {elapsed:.2f} 秒")
        
        if resp.status_code == 200:
            result = resp.json()
            print(f"\n✓ OCR 成功!")
            print(f"  处理页数: {result.get('num_pages', 'N/A')}")
            print(f"  输出目录: {result.get('output_dir', 'N/A')}")
            print(f"  Markdown 文件: {result.get('markdown_file', 'N/A')}")
            print(f"  服务器耗时: {result.get('duration', 'N/A'):.2f} 秒")
            
            # 检查输出文件
            markdown_file = result.get('markdown_file')
            if markdown_file and Path(markdown_file).exists():
                md_path = Path(markdown_file)
                size_kb = md_path.stat().st_size / 1024
                print(f"  输出大小: {size_kb:.2f} KB")
                
                # 读取并显示前 500 字符
                with open(md_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"\n输出内容预览 (前 500 字符):")
                    print("-" * 60)
                    print(content[:500])
                    if len(content) > 500:
                        print(f"... (共 {len(content)} 字符)")
                    print("-" * 60)
            else:
                print(f"  ⚠️  输出文件未生成")
            
            return True
        else:
            print(f"❌ OCR 失败")
            print(f"响应: {resp.text}")
            return False
            
    except requests.Timeout:
        print(f"❌ 请求超时 (>{elapsed:.0f}秒)")
        return False
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"❌ 请求失败 ({elapsed:.2f}秒): {e}")
        return False

def test_stability():
    """测试稳定性 - 连续请求"""
    print("\n" + "=" * 60)
    print("3. 稳定性测试 (3 次连续请求)")
    print("=" * 60)
    
    results = []
    for i in range(3):
        print(f"\n第 {i+1} 次请求...")
        try:
            resp = requests.get(f"{OCR_SERVICE_URL}/health", timeout=5)
            success = resp.status_code == 200
            results.append(success)
            print(f"  {'✓' if success else '❌'} 状态码: {resp.status_code}")
        except Exception as e:
            results.append(False)
            print(f"  ❌ 失败: {e}")
        
        if i < 2:
            time.sleep(1)
    
    success_rate = sum(results) / len(results) * 100
    print(f"\n成功率: {success_rate:.0f}% ({sum(results)}/{len(results)})")
    return success_rate == 100

def main():
    print("OCR MCP 服务测试")
    print(f"服务地址: {OCR_SERVICE_URL}")
    print(f"测试 PDF: {TEST_PDF}")
    print()
    
    # 运行测试
    test_results = {
        "健康检查": test_health(),
        "PDF OCR": test_ocr_pdf(),
        "稳定性": test_stability()
    }
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    for name, result in test_results.items():
        status = "✓ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(test_results.values())
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '❌ 部分失败'}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
