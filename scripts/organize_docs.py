#!/usr/bin/env python3
"""文档整理工具 - 批量转换文档为 Markdown"""

from pathlib import Path
from datetime import datetime
import hashlib
import re
from tqdm import tqdm

# Word 文档处理
from docx import Document

# Excel 处理
import pandas as pd

# PDF 处理
from pypdf import PdfReader


def needs_ocr(text: str) -> bool:
    """判断 PDF 是否需要 OCR"""
    if not text or len(text.strip()) < 50:
        return True
    
    chinese_words = re.findall(r'[\u4e00-\u9fff]{3,}', text)
    english_words = re.findall(r'[a-zA-Z]{4,}', text)
    valid_words = chinese_words + english_words
    
    if len(valid_words) < 10:
        return True
    
    valid_len = sum(len(w) for w in valid_words)
    if valid_len / len(text.strip()) < 0.2:
        return True
    
    return False


def extract_docx(docx_path: Path) -> str:
    """提取 Word 文档内容"""
    doc = Document(docx_path)
    file_hash = hashlib.sha256(docx_path.read_bytes()).hexdigest()
    
    md_content = f"""---
原始文件: {docx_path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
段落数: {len(doc.paragraphs)}
表格数: {len(doc.tables)}
---

"""
    
    lines = []
    
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            if para.style.name.startswith('Heading'):
                level = para.style.name[-1] if para.style.name[-1].isdigit() else '1'
                lines.append('#' * int(level) + ' ' + text)
            else:
                lines.append(text)
    
    for table in doc.tables:
        if table.rows:
            lines.append('| ' + ' | '.join(cell.text for cell in table.rows[0].cells) + ' |')
            lines.append('| ' + ' | '.join(['---'] * len(table.rows[0].cells)) + ' |')
            for row in table.rows[1:]:
                lines.append('| ' + ' | '.join(cell.text for cell in row.cells) + ' |')
            lines.append('')
    
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    return md_content


def extract_xlsx(xlsx_path: Path) -> str:
    """提取 Excel 内容"""
    file_hash = hashlib.sha256(xlsx_path.read_bytes()).hexdigest()
    all_sheets = pd.read_excel(xlsx_path, sheet_name=None)
    
    md_content = f"""---
原始文件: {xlsx_path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
工作表数量: {len(all_sheets)}
---

"""
    
    lines = []
    
    for sheet_name, df in all_sheets.items():
        lines.append(f"## {sheet_name}")
        lines.append("")
        table_lines = df.to_markdown(index=False).split('\n')
        lines.extend(table_lines)
        lines.append("")
    
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    return md_content


def extract_pdf(pdf_path: Path) -> tuple[str, bool]:
    """提取 PDF 内容，返回 (内容, 是否需要OCR)"""
    reader = PdfReader(pdf_path)
    file_hash = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    
    lines = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            lines.extend(text.split('\n'))
    
    full_text = '\n'.join(lines)
    
    if needs_ocr(full_text):
        return "", True
    
    md_content = f"""---
原始文件: {pdf_path.name}
文件哈希: sha256:{file_hash}
提取时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
总页数: {len(reader.pages)}
---

"""
    
    for i, line in enumerate(lines, 1):
        md_content += f'<a id="L{i}"></a>{line}\n'
    
    return md_content, False


def organize_directory(root_dir: Path):
    """整理目录下的所有文档"""
    results = {
        'success': [],
        'failed': [],
        'need_ocr': []
    }
    
    # 先收集所有文件
    all_files = [f for f in root_dir.rglob('*') if f.is_file() 
                 and f.suffix != '.md' and not f.name.startswith('00_索引')]
    
    # 带进度条处理
    for file_path in tqdm(all_files, desc="整理文档", unit="个"):
        output_path = file_path.with_suffix('.md')
        
        try:
            if file_path.suffix == '.docx':
                content = extract_docx(file_path)
                output_path.write_text(content, encoding='utf-8')
                results['success'].append(file_path)
                
            elif file_path.suffix in ['.xlsx', '.xls']:
                content = extract_xlsx(file_path)
                output_path.write_text(content, encoding='utf-8')
                results['success'].append(file_path)
                
            elif file_path.suffix == '.pdf':
                content, need_ocr = extract_pdf(file_path)
                if need_ocr:
                    results['need_ocr'].append(file_path)
                else:
                    output_path.write_text(content, encoding='utf-8')
                    results['success'].append(file_path)
            
            elif file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                results['need_ocr'].append(file_path)
                
        except Exception as e:
            results['failed'].append((file_path, str(e)))
    
    return results


def generate_index(root_dir: Path, results: dict):
    """生成索引文件"""
    index_content = f"""# 文档整理索引

**整理时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**成功转换**：{len(results['success'])} 个  
**需要OCR**：{len(results['need_ocr'])} 个  
**转换失败**：{len(results['failed'])} 个

## 文件清单

"""
    
    # 按目录分组
    by_dir = {}
    for file_path in results['success']:
        rel_path = file_path.relative_to(root_dir)
        dir_name = str(rel_path.parent) if rel_path.parent != Path('.') else '根目录'
        if dir_name not in by_dir:
            by_dir[dir_name] = []
        by_dir[dir_name].append(rel_path)
    
    for dir_name in sorted(by_dir.keys()):
        index_content += f"### {dir_name}\n\n"
        for rel_path in sorted(by_dir[dir_name]):
            md_path = rel_path.with_suffix('.md')
            index_content += f"- ✓ [{rel_path.name}]({md_path})\n"
        index_content += "\n"
    
    # 需要 OCR 的文件
    if results['need_ocr']:
        index_content += "## 需要 OCR 的文件\n\n"
        for file_path in results['need_ocr']:
            rel_path = file_path.relative_to(root_dir)
            index_content += f"- ⚠️ {rel_path} - 需要使用 deepseek-ocr skill\n"
        index_content += "\n"
    
    # 失败的文件
    if results['failed']:
        index_content += "## 转换失败的文件\n\n"
        for file_path, error in results['failed']:
            rel_path = file_path.relative_to(root_dir)
            index_content += f"- ✗ {rel_path} - {error}\n"
        index_content += "\n"
    
    index_path = root_dir / '00_索引.md'
    index_path.write_text(index_content, encoding='utf-8')
    return index_path


if __name__ == '__main__':
    root = Path('/workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent/01_项目资料')
    
    print("开始整理文档...")
    results = organize_directory(root)
    
    print(f"✓ 成功转换: {len(results['success'])} 个")
    print(f"⚠️ 需要OCR: {len(results['need_ocr'])} 个")
    print(f"✗ 转换失败: {len(results['failed'])} 个")
    
    print("\n生成索引文件...")
    index_path = generate_index(root, results)
    print(f"索引文件: {index_path}")
    
    print("\n完成！")
