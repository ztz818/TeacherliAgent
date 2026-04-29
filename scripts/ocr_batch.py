#!/usr/bin/env python3
"""批量 OCR 识别扫描件"""

from pathlib import Path
import requests
import hashlib
from datetime import datetime
from tqdm import tqdm


def ocr_batch_pdfs(pdf_paths: list[Path], batch_size: int = 5) -> dict:
    """批量 OCR PDF 文件"""
    url = "http://127.0.0.1:18000/ocr/pdf/upload/batch"
    prompt = "<image>\n<|grounding|>Convert the document to markdown."
    
    results = {'success': [], 'failed': []}
    
    for i in tqdm(range(0, len(pdf_paths), batch_size), desc="OCR批次", unit="批"):
        batch = pdf_paths[i:i+batch_size]
        files = []
        handles = []
        
        try:
            for pdf in batch:
                h = open(pdf, "rb")
                handles.append(h)
                files.append(("files", (pdf.name, h, "application/pdf")))
            
            resp = requests.post(url, files=files, data={"dpi": "144", "prompt": prompt}, timeout=300)
            
            if resp.status_code == 200:
                data = resp.json()
                if data.get("success"):
                    for pdf, result in zip(batch, data["results"]):
                        save_with_metadata(pdf, result["content"])
                        results['success'].append(pdf)
                else:
                    for pdf in batch:
                        results['failed'].append((pdf, data.get("error", "未知错误")))
            else:
                for pdf in batch:
                    results['failed'].append((pdf, f"HTTP {resp.status_code}"))
                    
        except Exception as e:
            for pdf in batch:
                results['failed'].append((pdf, str(e)))
        finally:
            for h in handles:
                h.close()
    
    return results


def ocr_images(image_paths: list[Path]) -> dict:
    """批量 OCR 图片文件"""
    url = "http://127.0.0.1:18000/ocr/image/upload"
    prompt = "<image>\n<|grounding|>Convert the document to markdown."
    
    results = {'success': [], 'failed': []}
    
    for img in tqdm(image_paths, desc="OCR图片", unit="个"):
        try:
            with open(img, "rb") as f:
                resp = requests.post(url, files={"file": f}, data={"prompt": prompt}, timeout=60)
            
            if resp.status_code == 200:
                data = resp.json()
                if data.get("success"):
                    save_with_metadata(img, data["content"])
                    results['success'].append(img)
                else:
                    results['failed'].append((img, data.get("error", "未知错误")))
            else:
                results['failed'].append((img, f"HTTP {resp.status_code}"))
                
        except Exception as e:
            results['failed'].append((img, str(e)))
    
    return results


def save_with_metadata(file_path: Path, markdown: str):
    """保存 Markdown 并添加元数据和行号锚点"""
    md_path = file_path.with_suffix('.md')
    
    file_hash = hashlib.sha256(file_path.read_bytes()).hexdigest()
    
    content = f"""---
原始文件: {file_path.name}
文件哈希: sha256:{file_hash}
OCR 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

"""
    
    lines = markdown.split('\n')
    for i, line in enumerate(lines, 1):
        content += f'<a id="L{i}"></a>{line}\n'
    
    md_path.write_text(content, encoding='utf-8')


def update_index(root_dir: Path, ocr_results: dict):
    """更新索引文件"""
    index_path = root_dir / '00_索引.md'
    
    if not index_path.exists():
        return
    
    content = index_path.read_text(encoding='utf-8')
    
    # 统计
    total_success = len(ocr_results['success'])
    total_failed = len(ocr_results['failed'])
    
    # 更新统计信息
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if line.startswith('**需要OCR**：'):
            lines[i] = f'**需要OCR**：0 个（已完成 {total_success} 个，失败 {total_failed} 个）'
            break
    
    # 移除"需要 OCR 的文件"部分，添加成功和失败列表
    new_lines = []
    skip = False
    
    for line in lines:
        if line.startswith('## 需要 OCR 的文件'):
            skip = True
            continue
        if skip and line.startswith('## '):
            skip = False
        if not skip:
            new_lines.append(line)
    
    # 添加 OCR 结果
    if ocr_results['success']:
        new_lines.append('\n## OCR 识别成功\n')
        by_dir = {}
        for file_path in ocr_results['success']:
            rel_path = file_path.relative_to(root_dir)
            dir_name = str(rel_path.parent) if rel_path.parent != Path('.') else '根目录'
            if dir_name not in by_dir:
                by_dir[dir_name] = []
            by_dir[dir_name].append(rel_path)
        
        for dir_name in sorted(by_dir.keys()):
            new_lines.append(f'### {dir_name}\n')
            for rel_path in sorted(by_dir[dir_name]):
                md_path = rel_path.with_suffix('.md')
                new_lines.append(f'- ✓ [{rel_path.name}]({md_path})')
            new_lines.append('')
    
    if ocr_results['failed']:
        new_lines.append('\n## OCR 识别失败\n')
        for file_path, error in ocr_results['failed']:
            rel_path = file_path.relative_to(root_dir)
            new_lines.append(f'- ✗ {rel_path} - {error}')
        new_lines.append('')
    
    index_path.write_text('\n'.join(new_lines), encoding='utf-8')


if __name__ == '__main__':
    root = Path('/workspace/nas-data/huya_projects/OpenAgents/projects/TeacherLiAgent/01_项目资料')
    
    # 检查服务
    try:
        resp = requests.get('http://127.0.0.1:18000/health', timeout=5)
        print(f"✓ OCR 服务正常: {resp.json()}")
    except Exception as e:
        print(f"✗ OCR 服务不可用: {e}")
        exit(1)
    
    # 收集需要 OCR 的文件
    pdfs = [f for f in root.rglob('*.pdf') if not f.with_suffix('.md').exists()]
    images = [f for f in root.rglob('*.jpg') if not f.with_suffix('.md').exists()]
    images += [f for f in root.rglob('*.JPG') if not f.with_suffix('.md').exists()]
    images += [f for f in root.rglob('*.jpeg') if not f.with_suffix('.md').exists()]
    images += [f for f in root.rglob('*.png') if not f.with_suffix('.md').exists()]
    
    print(f"\n待处理文件: {len(pdfs)} 个 PDF, {len(images)} 个图片")
    
    all_results = {'success': [], 'failed': []}
    
    # 处理 PDF
    if pdfs:
        print("\n开始处理 PDF...")
        pdf_results = ocr_batch_pdfs(pdfs, batch_size=5)
        all_results['success'].extend(pdf_results['success'])
        all_results['failed'].extend(pdf_results['failed'])
        print(f"✓ 成功: {len(pdf_results['success'])} 个")
        print(f"✗ 失败: {len(pdf_results['failed'])} 个")
    
    # 处理图片
    if images:
        print("\n开始处理图片...")
        img_results = ocr_images(images)
        all_results['success'].extend(img_results['success'])
        all_results['failed'].extend(img_results['failed'])
        print(f"✓ 成功: {len(img_results['success'])} 个")
        print(f"✗ 失败: {len(img_results['failed'])} 个")
    
    # 更新索引
    print("\n更新索引文件...")
    update_index(root, all_results)
    
    print("\n完成！")
    print(f"总计成功: {len(all_results['success'])} 个")
    print(f"总计失败: {len(all_results['failed'])} 个")
