#!/usr/bin/env python3
"""
测试 DeepSeek-OCR MCP 服务
使用 FastMCP Client 调用工具
"""
import sys
import asyncio
import base64
from pathlib import Path

# 添加 AgentScaffolds 到路径
sys.path.insert(0, "/workspace/nas-data/huya_projects/OpenAgents/AgentScaffolds")

from fastmcp import Client

# 测试 PDF 路径
TEST_PDF = Path("drafts/崇仁县国有资产运营有限公司/2021年审计财报(b000).pdf")


async def test_health_check():
    """测试健康检查"""
    print("=" * 60)
    print("1. 健康检查")
    print("=" * 60)
    
    # 连接到 MCP 服务器
    mcp_server_path = "/workspace/nas-data/huya_projects/OpenAgents/AgentScaffolds/mcps/deepseek_ocr/server.py"
    client = Client(mcp_server_path)
    
    try:
        async with client:
            # 调用健康检查工具
            result = await client.call_tool("health_check", {})
            print(f"✓ 健康检查成功")
            print(f"  状态: {result.data}")
            return True
    except Exception as e:
        print(f"✗ 健康检查失败: {e}")
        return False


async def test_ocr_pdf():
    """测试 PDF OCR"""
    print("\n" + "=" * 60)
    print("2. PDF OCR 测试")
    print("=" * 60)
    
    if not TEST_PDF.exists():
        print(f"✗ PDF 文件不存在: {TEST_PDF}")
        return False
    
    print(f"输入文件: {TEST_PDF}")
    print(f"文件大小: {TEST_PDF.stat().st_size / 1024 / 1024:.2f} MB")
    
    # 读取 PDF 并编码为 base64
    with open(TEST_PDF, 'rb') as f:
        pdf_bytes = f.read()
    pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')
    
    print(f"Base64 编码长度: {len(pdf_base64)} 字符")
    
    # 连接到 MCP 服务器
    mcp_server_path = "/workspace/nas-data/huya_projects/OpenAgents/AgentScaffolds/mcps/deepseek_ocr/server.py"
    client = Client(mcp_server_path)
    
    try:
        async with client:
            print("\n开始 OCR 处理...")
            
            # 调用 OCR 工具
            result = await client.call_tool("ocr_pdf", {
                "pdf_base64": pdf_base64,
                "filename": TEST_PDF.name
            })
            
            # 获取 Markdown 内容
            markdown_content = result.data
            
            if markdown_content and not markdown_content.startswith("OCR 处理"):
                print(f"\n✓ OCR 成功!")
                print(f"  输出长度: {len(markdown_content)} 字符")
                
                # 显示前 500 字符
                print(f"\n输出内容预览 (前 500 字符):")
                print("-" * 60)
                print(markdown_content[:500])
                if len(markdown_content) > 500:
                    print(f"... (共 {len(markdown_content)} 字符)")
                print("-" * 60)
                
                return True
            else:
                print(f"\n✗ OCR 失败")
                print(f"  错误: {markdown_content}")
                return False
                
    except Exception as e:
        print(f"\n✗ OCR 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    print("DeepSeek-OCR MCP 服务测试")
    print(f"测试 PDF: {TEST_PDF}")
    print()
    
    # 运行测试
    test_results = {
        "健康检查": await test_health_check(),
        "PDF OCR": await test_ocr_pdf(),
    }
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    for name, result in test_results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(test_results.values())
    print(f"\n总体结果: {'✓ 全部通过' if all_passed else '✗ 部分失败'}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
