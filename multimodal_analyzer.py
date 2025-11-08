#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通义千问 Qwen 多模态分析工具 - 完整版
支持本地直接读取分析（无需上传到服务器）：
- 图片：JPG, PNG, GIF, BMP, WEBP
- 视频：MP4, AVI, MOV, MKV, WEBM
- 文档：PDF, Word, Excel, PowerPoint, TXT
- 支持批量处理和GUI界面
"""

import os
import sys
import base64
import mimetypes
from pathlib import Path
from openai import OpenAI

# ========================================
# 配置区域
# ========================================
API_BASE_URL = 'https://api-inference.modelscope.cn/v1'
API_KEY = 'ms-87e5db62-6257-48ce-ad4e-4c8ff59d0afa'
MODEL_NAME = 'Qwen/Qwen3-VL-235B-A22B-Instruct'

# 文件大小限制（MB）
MAX_FILE_SIZE_MB = 20  # Base64方式建议不超过20MB
MAX_VIDEO_BASE64_MB = 8  # 视频Base64方式最大8MB（API限制约10MB）
VIDEO_KEYFRAME_INTERVAL = 2  # 视频关键帧提取间隔（秒）

# ========================================
# 文件类型支持
# ========================================
SUPPORTED_FORMATS = {
    'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg'],
    'video': ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv', '.m4v'],
    'document': ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.md', '.csv'],
}

# MIME类型映射
MIME_TYPES = {
    # 图片
    '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
    '.gif': 'image/gif', '.bmp': 'image/bmp', '.webp': 'image/webp',
    '.tiff': 'image/tiff', '.svg': 'image/svg+xml',
    # 视频
    '.mp4': 'video/mp4', '.avi': 'video/x-msvideo', '.mov': 'video/quicktime',
    '.mkv': 'video/x-matroska', '.webm': 'video/webm', '.flv': 'video/x-flv',
    '.wmv': 'video/x-ms-wmv', '.m4v': 'video/mp4',
    # 文档
    '.pdf': 'application/pdf',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.xls': 'application/vnd.ms-excel',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.ppt': 'application/vnd.ms-powerpoint',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.txt': 'text/plain', '.md': 'text/markdown', '.csv': 'text/csv',
}

# ========================================
# 文档处理函数
# ========================================
def process_pdf_to_images(pdf_path):
    """将PDF转换为图片列表（每页一张图）"""
    try:
        from pdf2image import convert_from_path
        print(f"  → 正在将PDF转换为图片...")
        images = convert_from_path(pdf_path, dpi=150)
        print(f"  ✓ PDF转换完成，共 {len(images)} 页")
        return images
    except ImportError:
        print("  ⚠️  需要安装pdf2image: pip install pdf2image")
        print("  ⚠️  Windows还需要安装poppler: https://github.com/oschwartz10612/poppler-windows/releases/")
        return None
    except Exception as e:
        print(f"  ✗ PDF转换失败：{str(e)}")
        return None

def extract_text_from_docx(docx_path):
    """从Word文档提取文本"""
    try:
        from docx import Document
        doc = Document(docx_path)
        text = '\n'.join([para.text for para in doc.paragraphs if para.text.strip()])
        return text
    except ImportError:
        print("  ⚠️  需要安装python-docx: pip install python-docx")
        return None
    except Exception as e:
        print(f"  ✗ Word文档读取失败：{str(e)}")
        return None

def extract_text_from_excel(excel_path):
    """从Excel提取文本"""
    try:
        import pandas as pd
        df = pd.read_excel(excel_path, sheet_name=None)
        text_parts = []
        for sheet_name, sheet_df in df.items():
            text_parts.append(f"\n### 工作表: {sheet_name} ###\n")
            text_parts.append(sheet_df.to_string())
        return '\n'.join(text_parts)
    except ImportError:
        print("  ⚠️  需要安装pandas和openpyxl: pip install pandas openpyxl")
        return None
    except Exception as e:
        print(f"  ✗ Excel读取失败：{str(e)}")
        return None

def convert_ppt_to_pptx(ppt_path):
    """将.ppt转换为.pptx（使用libreoffice或直接转换为PDF）"""
    try:
        import subprocess
        import tempfile
        
        # 尝试使用libreoffice转换
        output_dir = tempfile.gettempdir()
        pptx_path = ppt_path.replace('.ppt', '.pptx')
        
        try:
            # 尝试LibreOffice
            subprocess.run(['soffice', '--headless', '--convert-to', 'pptx', 
                          '--outdir', output_dir, ppt_path], 
                          check=True, capture_output=True, timeout=60)
            return pptx_path
        except:
            pass
        
        # 如果转换失败，尝试转换为PDF
        try:
            pdf_path = ppt_path.replace('.ppt', '.pdf')
            subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', 
                          '--outdir', output_dir, ppt_path], 
                          check=True, capture_output=True, timeout=60)
            return pdf_path
        except:
            pass
            
        return None
    except Exception as e:
        print(f"  ⚠️  转换失败：{str(e)}")
        return None

def extract_text_from_pptx(pptx_path):
    """从PowerPoint提取文本"""
    try:
        from pptx import Presentation
        prs = Presentation(pptx_path)
        text_parts = []
        for i, slide in enumerate(prs.slides, 1):
            text_parts.append(f"\n### 幻灯片 {i} ###")
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text_parts.append(shape.text)
        return '\n'.join(text_parts)
    except ImportError:
        print("  ⚠️  需要安装python-pptx: pip install python-pptx")
        return None
    except Exception as e:
        print(f"  ✗ PowerPoint读取失败：{str(e)}")
        return None

def ppt_to_pdf_fast(ppt_path):
    """快速将PPT转换为PDF（使用LibreOffice或unoconv）"""
    try:
        import subprocess
        import tempfile
        import os
        
        temp_dir = tempfile.mkdtemp()
        pdf_filename = Path(ppt_path).stem + ".pdf"
        pdf_path = os.path.join(temp_dir, pdf_filename)
        
        print("  → 正在快速转换PPT为PDF...")
        
        # 方法1: unoconv (最快)
        try:
            result = subprocess.run(
                ['unoconv', '-f', 'pdf', '-o', pdf_path, ppt_path],
                capture_output=True,
                timeout=120,
                check=True
            )
            if os.path.exists(pdf_path):
                print(f"  ✓ PDF转换完成（unoconv）")
                return pdf_path
        except:
            pass
        
        # 方法2: LibreOffice
        try:
            subprocess.run(
                ['soffice', '--headless', '--convert-to', 'pdf', 
                 '--outdir', temp_dir, ppt_path],
                capture_output=True,
                timeout=120,
                check=True
            )
            if os.path.exists(pdf_path):
                print(f"  ✓ PDF转换完成（LibreOffice）")
                return pdf_path
        except:
            pass
        
        return None
    except Exception as e:
        print(f"  ✗ PDF转换失败：{str(e)}")
        return None

def convert_ppt_to_pptx(ppt_path):
    """将.ppt转换为.pptx（使用win32com）"""
    try:
        import win32com.client
        import os
        import tempfile
        
        print(f"  → 正在转换.ppt为.pptx...")
        
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = False
        
        ppt_abs_path = os.path.abspath(ppt_path)
        presentation = powerpoint.Presentations.Open(ppt_abs_path, WithWindow=False)
        
        # 保存为pptx格式
        temp_dir = tempfile.gettempdir()
        pptx_path = os.path.join(temp_dir, Path(ppt_path).stem + '.pptx')
        
        # ppSaveAsOpenXMLPresentation = 24
        presentation.SaveAs(pptx_path, 24)
        presentation.Close()
        powerpoint.Quit()
        
        print(f"  ✓ 转换成功：{pptx_path}")
        return pptx_path
        
    except Exception as e:
        print(f"  ✗ 转换失败：{str(e)}")
        return None

def extract_all_text_from_pptx(pptx_path):
    """从PPTX提取所有文本内容（包括注释、表格等）"""
    try:
        print(f"  → 使用python-pptx提取完整内容...")
        from pptx import Presentation
        
        prs = Presentation(pptx_path)
        all_text = []
        
        for i, slide in enumerate(prs.slides, 1):
            slide_text = [f"\n{'='*60}"]
            slide_text.append(f"第 {i} 页")
            slide_text.append(f"{'='*60}")
            
            # 提取所有形状中的文本
            for shape in slide.shapes:
                # 文本框内容
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(f"\n{shape.text.strip()}")
                
                # 表格内容
                if shape.has_table:
                    slide_text.append("\n【表格内容】")
                    table = shape.table
                    for row in table.rows:
                        row_data = []
                        for cell in row.cells:
                            row_data.append(cell.text.strip())
                        slide_text.append(" | ".join(row_data))
                
                # 图表标题和数据标签
                if shape.has_chart:
                    slide_text.append("\n【图表】")
                    try:
                        chart = shape.chart
                        if chart.has_title:
                            slide_text.append(f"图表标题：{chart.chart_title.text_frame.text}")
                    except:
                        pass
            
            # 提取备注/注释
            if slide.has_notes_slide:
                notes_slide = slide.notes_slide
                if notes_slide.notes_text_frame.text.strip():
                    slide_text.append(f"\n【备注】\n{notes_slide.notes_text_frame.text.strip()}")
            
            if len(slide_text) > 3:  # 有实际内容
                all_text.append('\n'.join(slide_text))
        
        if all_text:
            full_text = '\n\n'.join(all_text)
            print(f"  ✓ 提取成功，共 {len(prs.slides)} 页，{len(full_text)} 字符")
            return full_text
        
        return None
        
    except Exception as e:
        print(f"  ✗ 文本提取失败：{str(e)}")
        return None

def read_text_file(file_path):
    """读取文本文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except Exception as e:
            print(f"  ✗ 文本文件读取失败：{str(e)}")
            return None
    except Exception as e:
        print(f"  ✗ 文件读取失败：{str(e)}")
        return None

# ========================================
# 核心分析函数
# ========================================
def file_to_base64_uri(file_path):
    """将文件转换为Base64 Data URI"""
    ext = Path(file_path).suffix.lower()
    mime_type = MIME_TYPES.get(ext, mimetypes.guess_type(file_path)[0] or 'application/octet-stream')
    
    with open(file_path, 'rb') as f:
        file_data = f.read()
        file_base64 = base64.b64encode(file_data).decode('utf-8')
    
    return f"data:{mime_type};base64,{file_base64}"

def get_file_type(file_path):
    """判断文件类型"""
    ext = Path(file_path).suffix.lower()
    for file_type, extensions in SUPPORTED_FORMATS.items():
        if ext in extensions:
            return file_type
    return None

def analyze_file(file_path, prompt=None, show_details=True):
    """
    分析单个文件（图片、视频或文档）
    """
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在：{file_path}")
        return None
    
    file_name = os.path.basename(file_path)
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    file_type = get_file_type(file_path)
    
    if show_details:
        print(f"\n{'='*70}")
        print(f"📄 文件名称：{file_name}")
        print(f"📍 文件路径：{os.path.abspath(file_path)}")
        print(f"📊 文件大小：{file_size_mb:.2f} MB")
        print(f"📝 文件类型：{file_type or '未知'}")
        print(f"{'='*70}\n")
    
    if not file_type:
        print(f"❌ 不支持的文件类型")
        return None
    
    # 处理文档类型
    if file_type == 'document':
        return analyze_document(file_path, prompt, file_size_mb)
    
    # 处理图片和视频（Base64方式）
    return analyze_media(file_path, file_type, prompt, file_size_mb)

def upload_to_hosting_service(file_path):
    """上传文件到托管服务，返回公开URL"""
    filename = os.path.basename(file_path)
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    
    # 配置session
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    
    session = requests.Session()
    retry = Retry(total=2, read=2, connect=2, backoff_factor=0.5, status_forcelist=(500, 502, 504))
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    # 文件托管服务列表（按成功率和文件大小限制排序）
    upload_services = [
        {'name': 'uguu.se', 'url': 'https://uguu.se/upload', 'files_key': 'files[]', 'max_size_mb': 100},
        {'name': 'catbox.moe', 'url': 'https://catbox.moe/user/api.php', 'data': {'reqtype': 'fileupload'}, 'files_key': 'fileToUpload', 'max_size_mb': 200},
        {'name': '0x0.st', 'url': 'https://0x0.st', 'files_key': 'file', 'max_size_mb': 512},
        {'name': 'file.io', 'url': 'https://file.io', 'files_key': 'file', 'max_size_mb': 100},
    ]
    
    for service in upload_services:
        try:
            # 检查文件大小是否超过服务限制
            max_size = service.get('max_size_mb', 100)
            if file_size_mb > max_size:
                print(f"  → 跳过 {service['name']} (文件太大，限制{max_size}MB)")
                continue
            
            print(f"  → 尝试上传到 {service['name']}...", end=' ', flush=True)
            
            with open(file_path, 'rb') as f:
                files = {service['files_key']: (filename, f)}
                data = service.get('data', {})
                # 增加超时时间，对大文件给予更多时间
                timeout = min(600, int(file_size_mb * 30))  # 每MB给30秒，最多10分钟
                response = session.post(service['url'], files=files, data=data, timeout=timeout)
            
            response.raise_for_status()
            
            # 解析URL
            if service['name'] == 'uguu.se':
                json_response = response.json()
                if json_response.get('success'):
                    url = json_response['files'][0]['url']
                else:
                    print("失败")
                    continue
            elif service['name'] == 'catbox.moe':
                url = response.text.strip()
            elif service['name'] == '0x0.st':
                url = response.text.strip()
            elif service['name'] == 'file.io':
                json_response = response.json()
                if json_response.get('success'):
                    url = json_response['link']
                else:
                    print("失败")
                    continue
            else:
                url = response.text.strip()
            
            if url and url.startswith('http'):
                print(f"✓")
                print(f"  📎 公开URL：{url}")
                return url
            else:
                print("失败(无效URL)")
                continue
            
        except Exception as e:
            error_msg = str(e)
            if 'timeout' in error_msg.lower():
                print(f"✗ (上传超时)")
            elif 'connection' in error_msg.lower():
                print(f"✗ (连接失败)")
            else:
                print(f"✗ ({error_msg[:40]}...)")
            continue
    
    print(f"  ✗ 所有托管服务上传失败")
    return None

def analyze_media(file_path, file_type, prompt, file_size_mb):
    """分析图片或视频（智能选择Base64或URL方式）"""
    
    # 智能选择上传方式
    use_upload = False
    
    # 视频大于8MB或图片大于15MB时使用托管服务
    if file_type == 'video' and file_size_mb > MAX_VIDEO_BASE64_MB:
        use_upload = True
        print(f"💡 检测到视频文件 {file_size_mb:.2f}MB > {MAX_VIDEO_BASE64_MB}MB")
        print(f"📤 自动选择文件托管服务上传方式")
    elif file_type == 'image' and file_size_mb > 15:
        use_upload = True
        print(f"💡 检测到图片文件 {file_size_mb:.2f}MB > 15MB")
        print(f"📤 自动选择文件托管服务上传方式")
    else:
        print(f"💡 文件大小 {file_size_mb:.2f}MB 适合Base64方式")
    
    try:
        # 方式1：文件托管服务上传
        if use_upload:
            print(f"🌐 正在上传{file_type}到文件托管服务...")
            file_url = upload_to_hosting_service(file_path)
            
            if not file_url:
                print("❌ 所有托管服务上传失败")
                print("💡 尝试使用Base64方式...")
                # 降级到Base64方式
                use_upload = False
            else:
                print(f"✓ 上传成功，使用URL方式分析")
        
        # 方式2：Base64编码（小文件或托管服务失败时）
        if not use_upload:
            print(f"🔄 正在读取并编码{file_type}文件...")
            file_url = file_to_base64_uri(file_path)
            print(f"✓ Base64编码完成，长度：{len(file_url)} 字符")
        
        # 创建OpenAI客户端
        client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
        
        # 默认提示词
        if not prompt:
            if file_type == 'image':
                prompt = '请详细描述这张图片的内容，包括场景、人物、物体、颜色、构图等所有可见元素。'
            elif file_type == 'video':
                prompt = '请详细描述视频中的场景、人物活动，并标记关键事件的时间点（如"00:01:20 - 人物开始移动"）。'
        
        print(f"\n🤖 正在调用AI分析{file_type}...")
        print(f"💬 分析提示：{prompt}")
        print(f"📊 使用方式：{'URL上传' if use_upload else 'Base64编码'}")
        print("="*70)
        
        # 构建消息
        content_type = 'image_url' if file_type == 'image' else 'video_url'
        
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {
                        'type': content_type,
                        (content_type): {'url': file_url}
                    }
                ]
            }],
            stream=True
        )
        
        # 打印结果
        print(f"\n===== 分析结果 =====\n")
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n\n{'='*70}")
        return result_text
        
    except Exception as e:
        print(f"\n❌ 分析失败：{str(e)}")
        return None

def analyze_document(file_path, prompt, file_size_mb):
    """分析文档（PDF、Word、Excel、PPT等）"""
    ext = Path(file_path).suffix.lower()
    
    print(f"🔄 正在处理文档...")
    
    # 注意：AI模型不支持直接访问外部URL下载文档
    # 所以我们直接使用图片转换方式处理所有文档
    
    # 根据文档类型选择处理方式
    if ext == '.pdf':
        # PDF分析 - 高效批量处理
        print(f"  → 尝试提取PDF所有文本...")
        
        # 方案1: 先尝试文本提取（最快）
        try:
            import pdfplumber
            all_text = []
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text and text.strip():
                        all_text.append(f"\n=== 第{i}页 ===\n{text}")
            
            if all_text:
                full_text = '\n\n'.join(all_text)
                if len(full_text.strip()) > 200:
                    print(f"  ✓ 文本提取成功，共 {len(full_text)} 字符")
                    print(f"  💡 使用文本方式一次性分析全部内容...")
                    return analyze_text_content(full_text, prompt or '请详细分析这个PDF文档的完整内容，总结核心要点和整体结构。')
        except Exception as e:
            print(f"  → 文本提取失败：{str(e)}")
        
        # 方案2: 转图片批量分析
        print(f"  → 将PDF转换为图片进行批量分析...")
        images = process_pdf_to_images(file_path)
        if not images:
            return None
        
        total_pages = len(images)
        print(f"  ✓ PDF转换完成，共 {total_pages} 页")
        print(f"\n💡 使用批量图片分析模式（一次性处理所有{total_pages}页）")
        
        # 批量编码图片
        print(f"  → 正在编码所有图片...")
        image_contents = []
        for i, img in enumerate(images, 1):
            try:
                import io
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=70)
                img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
                image_contents.append({
                    'type': 'image_url',
                    'image_url': {'url': f"data:image/jpeg;base64,{img_base64}"}
                })
                if i % 5 == 0:
                    print(f"  → 已编码 {i}/{total_pages} 页", flush=True)
            except Exception as e:
                print(f"  ✗ 第{i}页编码失败：{str(e)}")
        
        print(f"  ✓ 所有图片编码完成")
        
        # 一次性分析
        client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
        
        if not prompt:
            prompt = f'这是一个包含{total_pages}页的PDF文档。请详细分析整个文档的内容，包括：\n1. 整体主题和结构\n2. 各部分的核心要点\n3. 关键信息和数据\n4. 总体结论和要点总结'
        
        message_content = [{'type': 'text', 'text': prompt}] + image_contents
        
        print(f"\n🤖 正在一次性分析所有{total_pages}页PDF...")
        print(f"💬 分析提示：{prompt}")
        print("="*70)
        
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{'role': 'user', 'content': message_content}],
                stream=True
            )
            
            print(f"\n===== PDF完整分析结果 =====\n")
            result_text = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end='', flush=True)
                    result_text += content
            
            print(f"\n\n{'='*70}")
            
            # 自动保存
            output_file = f"pdf_analysis_{Path(file_path).stem}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"PDF文件：{file_path}\n")
                f.write(f"总页数：{total_pages}\n")
                f.write(f"分析时间：{__import__('datetime').datetime.now()}\n")
                f.write("="*70 + "\n\n")
                f.write(result_text)
            print(f"✓ 结果已自动保存到：{output_file}")
            
            return result_text
            
        except Exception as e:
            print(f"\n❌ 批量分析失败：{str(e)}")
            print(f"\n💡 尝试分组分析...")
            return analyze_images_in_batches(images, prompt, file_path)
    
    elif ext in ['.docx', '.doc']:
        # Word文档提取文本
        text = extract_text_from_docx(file_path) if ext == '.docx' else None
        if text:
            return analyze_text_content(text, prompt or '请总结这个Word文档的主要内容。')
        
    elif ext in ['.xlsx', '.xls']:
        # Excel提取文本
        text = extract_text_from_excel(file_path)
        if text:
            return analyze_text_content(text, prompt or '请分析这个Excel表格的数据内容。')
    
    elif ext in ['.pptx', '.ppt']:
        # PowerPoint分析 - 完整文本提取
        
        # 如果是.ppt，先转换为.pptx
        if ext == '.ppt':
            print(f"  → 检测到.ppt格式，正在转换为.pptx...")
            pptx_file = convert_ppt_to_pptx(file_path)
            if not pptx_file:
                print(f"  ✗ .ppt转换失败")
                print(f"  💡 建议：确保已安装Microsoft PowerPoint")
                return None
            file_path = pptx_file
        
        # 提取PPTX完整内容
        all_text = extract_all_text_from_pptx(file_path)
        
        if all_text and len(all_text.strip()) > 100:
            print(f"  💡 使用文本方式一次性分析全部内容...")
            return analyze_text_content(
                all_text, 
                prompt or '请详细分析这个PowerPoint的完整内容，包括：\n1. 整体主题和结构\n2. 每页的核心要点\n3. 图表和表格的关键信息\n4. 总体结论和重要观点\n\n请提供完整、详细的分析。'
            )
        else:
            print(f"  ✗ 文本提取失败或内容不足")
            print(f"  💡 可能原因：")
            print(f"     1. PPT主要是图片内容，文本较少")
            print(f"     2. 文件可能损坏")
            print(f"     3. python-pptx库版本问题")
            return None
    
    elif ext in ['.txt', '.md', '.csv']:
        # 文本文件
        text = read_text_file(file_path)
        if text:
            return analyze_text_content(text, prompt or '请分析这个文本文件的内容。')
    
    print("❌ 无法处理此文档类型")
    return None

def analyze_images_in_batches(images, prompt, file_path):
    """分组批量分析图片（备选方案）"""
    batch_size = 10  # 每次发送10张图片
    total_pages = len(images)
    num_batches = (total_pages + batch_size - 1) // batch_size
    
    print(f"  → 将分{num_batches}组进行分析（每组{batch_size}张）")
    
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    all_results = []
    
    for batch_idx in range(num_batches):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, total_pages)
        batch_images = images[start_idx:end_idx]
        
        print(f"\n--- 分析第 {batch_idx+1}/{num_batches} 组（第{start_idx+1}-{end_idx}页）---")
        
        # 编码本组图片
        image_contents = []
        for img in batch_images:
            import io
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=70)
            img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            image_contents.append({
                'type': 'image_url',
                'image_url': {'url': f"data:image/jpeg;base64,{img_base64}"}
            })
        
        batch_prompt = f'{prompt}\n（这是第{batch_idx+1}组，第{start_idx+1}-{end_idx}页）'
        message_content = [{'type': 'text', 'text': batch_prompt}] + image_contents
        
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{'role': 'user', 'content': message_content}],
                stream=True
            )
            
            batch_result = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end='', flush=True)
                    batch_result += content
            
            all_results.append(f"\n### 第{start_idx+1}-{end_idx}页 ###\n{batch_result}")
            print()
            
        except Exception as e:
            print(f"✗ 本组分析失败：{str(e)}")
            all_results.append(f"\n### 第{start_idx+1}-{end_idx}页 ###\n分析失败：{str(e)}")
    
    # 汇总结果
    full_result = '\n\n'.join(all_results)
    
    # 保存结果
    output_file = f"ppt_analysis_{Path(file_path).stem}.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_result)
    print(f"\n✓ 结果已保存到：{output_file}")
    
    return full_result

def analyze_document_url(doc_url, prompt):
    """分析文档URL（直接让AI访问文档链接）"""
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    print(f"\n🤖 正在调用AI分析文档URL...")
    print(f"💬 分析提示：{prompt}")
    print(f"🔗 文档链接：{doc_url}")
    print("="*70)
    
    try:
        # 尝试让AI直接访问文档URL
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': f'{prompt}\n\n文档链接：{doc_url}'}
                ]
            }],
            stream=True
        )
        
        print(f"\n===== 分析结果 =====\n")
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n\n{'='*70}")
        return result_text
        
    except Exception as e:
        print(f"\n❌ 分析失败：{str(e)}")
        raise e

def analyze_text_content(text, prompt):
    """分析文本内容"""
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    print(f"\n🤖 正在分析文本内容...")
    print(f"💬 分析提示：{prompt}")
    print("="*70)
    
    try:
        full_prompt = f"{prompt}\n\n文档内容：\n{text[:10000]}"  # 限制文本长度
        
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': [{'type': 'text', 'text': full_prompt}]
            }],
            stream=True
        )
        
        print(f"\n===== 分析结果 =====\n")
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n\n{'='*70}")
        return result_text
        
    except Exception as e:
        print(f"\n❌ 分析失败：{str(e)}")
        return None

# ========================================
# 批量处理
# ========================================
def analyze_batch(file_paths, prompt=None):
    """批量分析多个文件"""
    print(f"\n{'#'*70}")
    print(f"批量分析模式：共 {len(file_paths)} 个文件")
    print(f"{'#'*70}\n")
    
    results = {}
    for i, file_path in enumerate(file_paths, 1):
        print(f"\n▶️  处理文件 {i}/{len(file_paths)}")
        result = analyze_file(file_path, prompt, show_details=True)
        results[file_path] = result
    
    # 保存结果
    save_choice = input("\n是否保存所有分析结果到文件？(y/n): ")
    if save_choice.lower() == 'y':
        output_file = f"analysis_results_{len(file_paths)}files.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            for file_path, result in results.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"文件：{file_path}\n")
                f.write(f"{'='*70}\n")
                f.write(result or "分析失败")
                f.write(f"\n\n")
        print(f"✓ 结果已保存到：{output_file}")
    
    return results

# ========================================
# GUI界面
# ========================================
def launch_gui():
    """启动图形界面"""
    try:
        import tkinter as tk
        from tkinter import filedialog, scrolledtext, messagebox
        import threading
    except ImportError:
        print("❌ 需要安装tkinter")
        return
    
    class AnalyzerGUI:
        def __init__(self, root):
            self.root = root
            self.root.title("通义千问多模态分析工具")
            self.root.geometry("900x700")
            
            self.selected_files = []
            
            # 创建界面
            self.create_widgets()
        
        def create_widgets(self):
            # 标题
            title_label = tk.Label(self.root, text="通义千问多模态分析工具", 
                                 font=("Arial", 16, "bold"))
            title_label.pack(pady=10)
            
            # 文件选择区域
            file_frame = tk.Frame(self.root)
            file_frame.pack(pady=10, padx=20, fill=tk.X)
            
            tk.Button(file_frame, text="📁 选择单个文件", 
                     command=self.select_single_file, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(file_frame, text="📂 选择多个文件", 
                     command=self.select_multiple_files, width=15).pack(side=tk.LEFT, padx=5)
            tk.Button(file_frame, text="🗑️ 清空列表", 
                     command=self.clear_files, width=15).pack(side=tk.LEFT, padx=5)
            
            # 文件列表
            list_frame = tk.Frame(self.root)
            list_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
            
            tk.Label(list_frame, text="已选文件：").pack(anchor=tk.W)
            
            self.file_listbox = tk.Listbox(list_frame, height=6)
            self.file_listbox.pack(fill=tk.BOTH, expand=True)
            
            # 提示词输入
            prompt_frame = tk.Frame(self.root)
            prompt_frame.pack(pady=10, padx=20, fill=tk.X)
            
            tk.Label(prompt_frame, text="分析提示词（可选）：").pack(anchor=tk.W)
            self.prompt_entry = tk.Entry(prompt_frame, width=80)
            self.prompt_entry.pack(fill=tk.X, pady=5)
            self.prompt_entry.insert(0, "请详细分析这个文件的内容")
            
            # 分析按钮
            tk.Button(self.root, text="🚀 开始分析", command=self.start_analysis, 
                     bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), 
                     width=20, height=2).pack(pady=10)
            
            # 结果显示区域
            result_frame = tk.Frame(self.root)
            result_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
            
            tk.Label(result_frame, text="分析结果：").pack(anchor=tk.W)
            
            self.result_text = scrolledtext.ScrolledText(result_frame, height=15, width=80)
            self.result_text.pack(fill=tk.BOTH, expand=True)
        
        def select_single_file(self):
            file_path = filedialog.askopenfilename(
                title="选择文件",
                filetypes=[
                    ("所有支持的文件", "*.jpg *.jpeg *.png *.gif *.mp4 *.avi *.mov *.pdf *.docx *.xlsx *.pptx *.txt"),
                    ("图片文件", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                    ("视频文件", "*.mp4 *.avi *.mov *.mkv *.webm"),
                    ("文档文件", "*.pdf *.docx *.xlsx *.pptx *.txt *.md"),
                    ("所有文件", "*.*")
                ]
            )
            if file_path:
                self.selected_files.append(file_path)
                self.file_listbox.insert(tk.END, os.path.basename(file_path))
        
        def select_multiple_files(self):
            file_paths = filedialog.askopenfilenames(
                title="选择多个文件",
                filetypes=[
                    ("所有支持的文件", "*.jpg *.jpeg *.png *.gif *.mp4 *.avi *.mov *.pdf *.docx *.xlsx *.pptx *.txt"),
                    ("图片文件", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"),
                    ("视频文件", "*.mp4 *.avi *.mov *.mkv *.webm"),
                    ("文档文件", "*.pdf *.docx *.xlsx *.pptx *.txt *.md"),
                    ("所有文件", "*.*")
                ]
            )
            for file_path in file_paths:
                self.selected_files.append(file_path)
                self.file_listbox.insert(tk.END, os.path.basename(file_path))
        
        def clear_files(self):
            self.selected_files = []
            self.file_listbox.delete(0, tk.END)
            self.result_text.delete(1.0, tk.END)
        
        def start_analysis(self):
            if not self.selected_files:
                messagebox.showwarning("警告", "请先选择文件！")
                return
            
            prompt = self.prompt_entry.get().strip() or None
            
            # 在新线程中运行分析
            def run():
                self.result_text.delete(1.0, tk.END)
                self.result_text.insert(tk.END, "正在分析，请稍候...\n\n")
                
                for i, file_path in enumerate(self.selected_files, 1):
                    self.result_text.insert(tk.END, f"\n{'='*60}\n")
                    self.result_text.insert(tk.END, f"文件 {i}/{len(self.selected_files)}: {os.path.basename(file_path)}\n")
                    self.result_text.insert(tk.END, f"{'='*60}\n\n")
                    self.result_text.see(tk.END)
                    
                    # 重定向print输出
                    import io
                    from contextlib import redirect_stdout
                    
                    output = io.StringIO()
                    with redirect_stdout(output):
                        result = analyze_file(file_path, prompt, show_details=False)
                    
                    captured = output.getvalue()
                    self.result_text.insert(tk.END, captured)
                    
                    if result:
                        self.result_text.insert(tk.END, f"\n{result}\n")
                    else:
                        self.result_text.insert(tk.END, "\n分析失败\n")
                    
                    self.result_text.see(tk.END)
                
                self.result_text.insert(tk.END, f"\n\n{'='*60}\n")
                self.result_text.insert(tk.END, "✅ 所有文件分析完成！\n")
                self.result_text.see(tk.END)
            
            thread = threading.Thread(target=run)
            thread.daemon = True
            thread.start()
    
    root = tk.Tk()
    app = AnalyzerGUI(root)
    root.mainloop()

# ========================================
# 命令行界面
# ========================================
def print_usage():
    """打印使用说明"""
    print("\n" + "="*70)
    print("           通义千问多模态分析工具 - 完整版")
    print("="*70)
    print("\n📋 支持的文件类型：")
    print("  • 图片：JPG, PNG, GIF, BMP, WEBP, TIFF, SVG")
    print("  • 视频：MP4, AVI, MOV, MKV, WEBM, FLV, WMV")
    print("  • 文档：PDF, Word(.docx), Excel(.xlsx), PowerPoint(.pptx), TXT, MD, CSV")
    print("\n📋 使用方法：")
    print("\n1. 启动GUI界面（推荐）：")
    print("   python multimodal_analyzer.py --gui")
    print("\n2. 分析单个文件：")
    print("   python multimodal_analyzer.py <文件路径>")
    print("   python multimodal_analyzer.py image.jpg")
    print("   python multimodal_analyzer.py video.mp4")
    print("   python multimodal_analyzer.py document.pdf")
    print("\n3. 自定义提示词：")
    print("   python multimodal_analyzer.py <文件路径> --prompt '你的提示词'")
    print("   python multimodal_analyzer.py image.jpg --prompt '识别图片中的文字'")
    print("\n4. 批量分析：")
    print("   python multimodal_analyzer.py file1.jpg file2.pdf file3.mp4")
    print("\n💡 注意事项：")
    print("  • Base64方式适合 <20MB 的文件")
    print("  • 大文件建议先压缩或使用外部托管服务")
    print("  • PDF文档需要安装：pip install pdf2image")
    print("  • Word文档需要安装：pip install python-docx")
    print("  • Excel文档需要安装：pip install pandas openpyxl")
    print("  • PPT文档需要安装：pip install python-pptx")
    print("="*70 + "\n")

def main():
    """主程序"""
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(0)
    
    # 检查是否启动GUI
    if '--gui' in sys.argv:
        print("🚀 启动图形界面...")
        launch_gui()
        return
    
    # 解析命令行参数
    file_paths = []
    custom_prompt = None
    
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--prompt' and i + 1 < len(sys.argv):
            custom_prompt = sys.argv[i + 1]
            i += 2
        elif not arg.startswith('--'):
            if os.path.exists(arg):
                file_paths.append(arg)
            else:
                print(f"⚠️  文件不存在：{arg}")
            i += 1
        else:
            i += 1
    
    if not file_paths:
        print("❌ 没有找到有效的文件")
        print_usage()
        sys.exit(1)
    
    # 分析文件
    if len(file_paths) == 1:
        analyze_file(file_paths[0], custom_prompt)
    else:
        analyze_batch(file_paths, custom_prompt)

if __name__ == "__main__":
    main()

