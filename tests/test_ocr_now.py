import sys
import asyncio
import base64
from pathlib import Path

sys.path.insert(0, "/workspace/nas-data/huya_projects/OpenAgents/AgentScaffolds")
from fastmcp import Client

async def main():
    pdf_path = Path("drafts/崇仁县国有资产运营有限公司/2021年审计财报(b000).pdf")
    
    # 读取 PDF
    with open(pdf_path, 'rb') as f:
        pdf_base64 = base64.b64encode(f.read()).decode('utf-8')
    
    # 调用 MCP 服务
    mcp_server = "/workspace/nas-data/huya_projects/OpenAgents/AgentScaffolds/mcps/deepseek_ocr/server.py"
    client = Client(mcp_server)
    
    async with client:
        result = await client.call_tool("ocr_pdf", {
            "pdf_base64": pdf_base64,
            "filename": pdf_path.name
        })
        
        markdown = result.data
        
        # 保存结果
        output_file = Path("drafts/2021年审计财报_ocr.md")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(markdown)
        
        print(f"OCR 完成！输出文件: {output_file}")
        print(f"内容长度: {len(markdown)} 字符")
        print(f"\n前 1000 字符预览:\n{markdown[:1000]}")

asyncio.run(main())
