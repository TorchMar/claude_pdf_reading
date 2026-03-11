#!/usr/bin/env python3
"""
PDF解析器 - Claude Code Skill
支持解析课件、论文、教材等各类PDF文档，提取文字、表格和结构信息。
"""

import sys
import os
import io
import json
import argparse
import tempfile
import pdfplumber
import pypdfium2

# 强制UTF-8输出，避免Windows终端GBK编码错误
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def extract_page_text(page):
    """提取单页的文本内容"""
    text = page.extract_text()
    if text and text.strip():
        return text.strip()
    # 尝试使用不同的提取策略
    text = page.extract_text(x_tolerance=3, y_tolerance=3)
    if text and text.strip():
        return text.strip()
    return None


def extract_page_tables(page):
    """提取单页中的表格，返回Markdown格式"""
    tables = page.extract_tables()
    if not tables:
        return []
    
    md_tables = []
    for table in tables:
        if not table or len(table) < 1:
            continue
        # 清理单元格
        cleaned = []
        for row in table:
            cleaned.append([str(cell).strip() if cell else "" for cell in row])
        
        # 转为Markdown表格
        if len(cleaned) < 1:
            continue
        header = cleaned[0]
        md = "| " + " | ".join(header) + " |\n"
        md += "| " + " | ".join(["---"] * len(header)) + " |\n"
        for row in cleaned[1:]:
            # 确保列数一致
            while len(row) < len(header):
                row.append("")
            md += "| " + " | ".join(row[:len(header)]) + " |\n"
        md_tables.append(md.strip())
    
    return md_tables


def extract_metadata(pdf):
    """提取PDF元数据"""
    meta = pdf.metadata or {}
    return {k: str(v) for k, v in meta.items() if v}


def render_pages_as_images(file_path, page_numbers, image_dir, scale=2):
    """
    将PDF页面渲染为PNG图片，用于课件中图表/公式等视觉内容的识别。
    
    Args:
        file_path: PDF文件路径
        page_numbers: 要渲染的页码列表 (1-based)
        image_dir: 图片保存目录
        scale: 渲染缩放倍数，默认2（即144 DPI）
    
    Returns:
        dict: {页码: 图片文件路径}
    """
    os.makedirs(image_dir, exist_ok=True)
    image_paths = {}
    
    pdf_doc = pypdfium2.PdfDocument(file_path)
    try:
        for page_num in page_numbers:
            idx = page_num - 1
            if idx < 0 or idx >= len(pdf_doc):
                continue
            page = pdf_doc[idx]
            bitmap = page.render(scale=scale)
            pil_image = bitmap.to_pil()
            
            basename = os.path.splitext(os.path.basename(file_path))[0]
            img_filename = f"{basename}_page_{page_num}.png"
            img_path = os.path.join(image_dir, img_filename)
            pil_image.save(img_path, "PNG")
            image_paths[page_num] = img_path
    finally:
        pdf_doc.close()
    
    return image_paths


def read_pdf(file_path, page_range=None, extract_tables=True, output_format="markdown",
             extract_images=False, image_dir=None):
    """
    解析PDF文件，提取文字、表格内容，可选渲染页面为图片。
    
    Args:
        file_path: PDF文件路径
        page_range: 页码范围，如 "1-5" 或 "1,3,5" 或 None(全部)
        extract_tables: 是否提取表格
        output_format: 输出格式 "markdown" 或 "json"
        extract_images: 是否将页面渲染为图片（用于识别图表/公式）
        image_dir: 图片保存目录，默认为PDF同目录下的 pdf_images/ 子文件夹
    
    Returns:
        解析后的文档内容字符串
    """
    if not os.path.exists(file_path):
        return f"错误: 文件不存在 - {file_path}"
    
    if not file_path.lower().endswith('.pdf'):
        return f"错误: 不是PDF文件 - {file_path}"

    try:
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            metadata = extract_metadata(pdf)
            
            # 解析页码范围
            pages_to_process = _parse_page_range(page_range, total_pages)
            
            # 渲染页面为图片
            image_paths = {}
            if extract_images:
                if not image_dir:
                    image_dir = os.path.join(os.path.dirname(os.path.abspath(file_path)), "pdf_images")
                image_paths = render_pages_as_images(file_path, pages_to_process, image_dir)
            
            results = {
                "file": os.path.basename(file_path),
                "total_pages": total_pages,
                "metadata": metadata,
                "pages": []
            }
            
            for page_num in pages_to_process:
                if page_num < 1 or page_num > total_pages:
                    continue
                page = pdf.pages[page_num - 1]
                
                page_data = {
                    "page": page_num,
                    "text": extract_page_text(page) or "[此页无可提取的文字内容]",
                    "tables": []
                }
                
                if extract_tables:
                    page_data["tables"] = extract_page_tables(page)
                
                if page_num in image_paths:
                    page_data["image"] = image_paths[page_num]
                
                results["pages"].append(page_data)
            
            if extract_images and image_paths:
                results["image_dir"] = image_dir
            
            if output_format == "json":
                return json.dumps(results, ensure_ascii=False, indent=2)
            else:
                return _format_as_markdown(results)
                
    except Exception as e:
        return f"错误: 解析PDF失败 - {str(e)}"


def _parse_page_range(page_range, total_pages):
    """解析页码范围字符串"""
    if not page_range:
        return list(range(1, total_pages + 1))
    
    pages = set()
    for part in page_range.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            start = max(1, int(start.strip()))
            end = min(total_pages, int(end.strip()))
            pages.update(range(start, end + 1))
        else:
            pages.add(int(part))
    return sorted(pages)


def _format_as_markdown(results):
    """将解析结果格式化为Markdown"""
    lines = []
    lines.append(f"# {results['file']}")
    lines.append(f"**总页数:** {results['total_pages']}")
    
    if results['metadata']:
        meta = results['metadata']
        if 'Title' in meta:
            lines.append(f"**标题:** {meta['Title']}")
        if 'Author' in meta:
            lines.append(f"**作者:** {meta['Author']}")
        if 'Subject' in meta:
            lines.append(f"**主题:** {meta['Subject']}")
    
    lines.append("")
    lines.append("---")
    lines.append("")
    
    for page_data in results['pages']:
        lines.append(f"## 第 {page_data['page']} 页")
        lines.append("")
        lines.append(page_data['text'])
        lines.append("")
        
        if page_data['tables']:
            for i, table in enumerate(page_data['tables'], 1):
                lines.append(f"### 表格 {i}")
                lines.append("")
                lines.append(table)
                lines.append("")
        
        if 'image' in page_data:
            lines.append(f"**页面图片:** {page_data['image']}")
            lines.append("")
        
        lines.append("---")
        lines.append("")
    
    return "\n".join(lines)


def read_pdf_pages_summary(file_path):
    """快速浏览PDF结构：每页字数和是否有表格"""
    if not os.path.exists(file_path):
        return f"错误: 文件不存在 - {file_path}"
    
    try:
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            metadata = extract_metadata(pdf)
            
            lines = [f"# {os.path.basename(file_path)} - 文档概览"]
            lines.append(f"**总页数:** {total_pages}")
            
            if metadata:
                for k, v in metadata.items():
                    lines.append(f"**{k}:** {v}")
            
            lines.append("")
            lines.append("| 页码 | 字数 | 有表格 |")
            lines.append("| --- | --- | --- |")
            
            for page in pdf.pages:
                text = page.extract_text() or ""
                char_count = len(text.strip())
                has_tables = "✅" if page.extract_tables() else "❌"
                lines.append(f"| {page.page_number} | {char_count} | {has_tables} |")
            
            return "\n".join(lines)
    except Exception as e:
        return f"错误: 解析PDF失败 - {str(e)}"


def main():
    parser = argparse.ArgumentParser(description="PDF解析器 - 提取文字、表格和图片内容")
    parser.add_argument("file", help="PDF文件路径")
    parser.add_argument("--pages", "-p", default=None,
                        help="页码范围，如 '1-5' 或 '1,3,5'，默认全部")
    parser.add_argument("--no-tables", action="store_true",
                        help="不提取表格")
    parser.add_argument("--format", "-f", choices=["markdown", "json"],
                        default="markdown", help="输出格式 (默认: markdown)")
    parser.add_argument("--summary", "-s", action="store_true",
                        help="仅输出文档结构概览")
    parser.add_argument("--extract-images", "-i", action="store_true",
                        help="将页面渲染为PNG图片（用于识别图表、公式等视觉内容）")
    parser.add_argument("--image-dir", default=None,
                        help="图片保存目录（默认: PDF同目录下的 pdf_images/）")
    
    args = parser.parse_args()
    
    if args.summary:
        print(read_pdf_pages_summary(args.file))
    else:
        print(read_pdf(args.file, args.pages, not args.no_tables, args.format,
                       args.extract_images, args.image_dir))


if __name__ == "__main__":
    main()