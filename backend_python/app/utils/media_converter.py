"""
媒体URL转换工具 - 将本地文件路径转换为服务器可访问的URL
生产环境：直接返回服务器上的公开URL
开发环境：可选上传到临时图床
"""
import base64
import mimetypes
import requests
import tempfile
import os
import asyncio
from pathlib import Path
from typing import Optional
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from functools import partial
from ..config.settings import get_settings

settings = get_settings()

# MIME类型映射
MIME_TYPES = {
    # 图片
    '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
    '.gif': 'image/gif', '.bmp': 'image/bmp', '.webp': 'image/webp',
    # 视频
    '.mp4': 'video/mp4', '.avi': 'video/x-msvideo', '.mov': 'video/quicktime',
    '.mkv': 'video/x-matroska', '.webm': 'video/webm',
}


def file_to_base64_uri(file_path: str) -> str:
    """将本地文件转换为Base64 Data URI"""
    ext = Path(file_path).suffix.lower()
    mime_type = MIME_TYPES.get(ext, mimetypes.guess_type(file_path)[0] or 'application/octet-stream')
    
    with open(file_path, 'rb') as f:
        file_data = f.read()
        file_base64 = base64.b64encode(file_data).decode('utf-8')
    
    return f"data:{mime_type};base64,{file_base64}"


def upload_to_hosting_service(file_path: str) -> Optional[str]:
    """
    上传文件到公共托管服务，返回可访问的URL
    
    尝试多个服务：uguu.se, catbox.moe, 0x0.st, file.io
    """
    filename = os.path.basename(file_path)
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    
    print(f"  → 文件大小: {file_size_mb:.2f} MB")
    
    # 配置session（带重试）
    session = requests.Session()
    retry = Retry(total=3, read=3, connect=3, backoff_factor=1.0, status_forcelist=(500, 502, 503, 504))
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    # 文件托管服务列表
    upload_services = [
        {
            'name': 'uguu.se',
            'url': 'https://uguu.se/upload',
            'files_key': 'files[]',
            'max_size_mb': 100,
            'parse': lambda r: r.json()['files'][0]['url'] if r.json().get('success') else None
        },
        {
            'name': 'catbox.moe',
            'url': 'https://catbox.moe/user/api.php',
            'data': {'reqtype': 'fileupload'},
            'files_key': 'fileToUpload',
            'max_size_mb': 200,
            'parse': lambda r: r.text.strip() if r.text.strip().startswith('http') else None
        },
        {
            'name': '0x0.st',
            'url': 'https://0x0.st',
            'files_key': 'file',
            'max_size_mb': 512,
            'parse': lambda r: r.text.strip() if r.text.strip().startswith('http') else None
        },
        {
            'name': 'file.io',
            'url': 'https://file.io',
            'files_key': 'file',
            'max_size_mb': 100,
            'parse': lambda r: r.json()['link'] if r.json().get('success') else None
        },
    ]
    
    for service in upload_services:
        try:
            # 检查文件大小
            max_size = service.get('max_size_mb', 100)
            if file_size_mb > max_size:
                print(f"  → 跳过 {service['name']} (文件超过{max_size}MB限制)")
                continue
            
            print(f"  → 尝试上传到 {service['name']}...", end=' ', flush=True)
            
            with open(file_path, 'rb') as f:
                files = {service['files_key']: (filename, f)}
                data = service.get('data', {})
                # 超时时间：每MB给60秒，最少60秒，最多15分钟
                timeout = max(60, min(900, int(file_size_mb * 60)))
                response = session.post(service['url'], files=files, data=data, timeout=timeout)
            
            response.raise_for_status()
            
            # 解析URL
            url = service['parse'](response)
            
            if url and url.startswith('http'):
                print(f"✓")
                print(f"  📎 公开URL: {url}")
                return url
            else:
                print("✗ (无效响应)")
                continue
            
        except Exception as e:
            error_msg = str(e)
            if 'timeout' in error_msg.lower():
                print(f"✗ (超时)")
            elif 'connection' in error_msg.lower():
                print(f"✗ (连接失败)")
            else:
                print(f"✗ ({error_msg[:30]}...)")
            continue
    
    print(f"  ✗ 所有托管服务上传失败")
    return None


def download_url_to_temp(url: str) -> Optional[str]:
    """下载URL到临时文件"""
    try:
        print(f"  → 下载文件: {url[:80]}...", flush=True)
        
        # 配置session（带重试和超时）
        session = requests.Session()
        retry = Retry(total=3, backoff_factor=0.5, status_forcelist=(500, 502, 503, 504))
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        
        response = session.get(url, timeout=120, stream=True)
        response.raise_for_status()
        
        # 获取文件扩展名
        content_type = response.headers.get('Content-Type', '')
        if 'image' in content_type:
            if 'jpeg' in content_type or 'jpg' in content_type:
                ext = '.jpg'
            elif 'png' in content_type:
                ext = '.png'
            elif 'gif' in content_type:
                ext = '.gif'
            elif 'webp' in content_type:
                ext = '.webp'
            else:
                ext = '.jpg'
        elif 'video' in content_type:
            if 'mp4' in content_type:
                ext = '.mp4'
            elif 'webm' in content_type:
                ext = '.webm'
            elif 'quicktime' in content_type:
                ext = '.mov'
            else:
                ext = '.mp4'
        else:
            # 从URL推断
            ext = Path(url.split('?')[0]).suffix or '.jpg'
        
        # 保存到临时文件
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        
        # 分块写入并显示进度
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                temp_file.write(chunk)
                downloaded += len(chunk)
        
        temp_file.close()
        
        file_size_mb = os.path.getsize(temp_file.name) / (1024 * 1024)
        print(f"  ✓ 下载完成: {file_size_mb:.2f} MB")
        
        return temp_file.name
        
    except Exception as e:
        print(f"  ✗ 下载失败: {e}")
        return None


def _convert_media_url_sync(url: str, media_type: str = 'image') -> str:
    """
    统一转换策略：
    生产环境：将本地文件路径转换为服务器公开URL
    开发环境：可选上传到临时图床
    
    Args:
        url: 原始URL（可能是本地服务器URL或file://路径）
        media_type: 'image' 或 'video'
    
    Returns:
        公共可访问的 URL
    """
    print(f"\n{'='*70}")
    print(f"🔄 开始转换 {media_type.upper()} URL")
    print(f"{'='*70}")
    print(f"📍 原始URL: {url}")
    
    # 如果是本地文件路径（file://）
    if url.startswith('file://'):
        print(f"💾 检测到本地文件路径")
        # 提取本地路径
        local_path = url.replace('file://', '')
        # Windows路径兼容
        if not local_path.startswith('/') and ':' in local_path:
            # 已经是 D:/path/to/file 格式
            pass
        
        if os.path.exists(local_path):
            print(f"  ✓ 本地文件存在: {local_path}")
            file_size_mb = os.path.getsize(local_path) / (1024 * 1024)
            print(f"  ✓ 文件大小: {file_size_mb:.2f} MB")
            
            # 生产环境：转换为服务器公开URL
            if settings.NODE_ENV == "production":
                upload_dir = settings.UPLOAD_DIR
                # 标准化路径分隔符
                local_path_normalized = local_path.replace('\\', '/')
                upload_dir_normalized = upload_dir.replace('\\', '/')
                
                if local_path_normalized.startswith(upload_dir_normalized):
                    relative_path = local_path_normalized[len(upload_dir_normalized):]
                    public_url = f"{settings.UPLOAD_URL_PREFIX}{relative_path}"
                    print(f"  ✓ 生产环境：转换为服务器URL")
                    print(f"  📎 公开URL: {public_url}")
                    print(f"✅ 转换成功！")
                    print(f"\n{'='*70}")
                    print(f"✅ {media_type.upper()} URL转换完成！")
                    print(f"{'='*70}\n")
                    return public_url
                else:
                    print(f"⚠️  文件不在上传目录中: {local_path}")
                    print(f"⚠️  上传目录: {upload_dir}")
            
            # 开发环境：直接返回file://路径（仅用于测试）
            print(f"  ℹ️  开发环境：返回本地文件路径")
            print(f"{'='*70}\n")
            return url
        else:
            print(f"  ✗ 本地文件不存在: {local_path}")
            print(f"  ⚠️  将尝试作为HTTP URL下载")
            # 继续下面的HTTP下载流程
    
    # 如果是常见的公共CDN，可能可以直接使用
    public_domains = ['uguu.se', 'catbox.moe', '0x0.st', 'file.io', 'imgur.com', 
                      'cloudinary.com', 'amazonaws.com', 'aliyuncs.com']
    if any(domain in url for domain in public_domains):
        print(f"ℹ️  检测到公共CDN域名，可直接使用")
        print(f"{'='*70}\n")
        return url
    
    try:
        # 下载到本地临时文件，然后上传到托管服务
        print(f"📥 步骤1: 下载文件到本地...")
        temp_file = download_url_to_temp(url)
        if not temp_file:
            print(f"❌ 无法下载文件")
            print(f"{'='*70}\n")
            raise Exception("无法下载文件")
        
        file_size_mb = os.path.getsize(temp_file) / (1024 * 1024)
        print(f"✅ 下载成功，文件大小: {file_size_mb:.2f} MB")
        
        # 上传到公共托管服务
        print(f"\n☁️  步骤2: 上传到 uguu.se 公共托管服务...")
        hosted_url = upload_to_hosting_service(temp_file)
        
        # 清理临时文件
        try:
            os.unlink(temp_file)
            print(f"🗑️  临时文件已清理")
        except:
            pass
        
        if hosted_url:
            print(f"✅ 上传成功！")
            print(f"\n{'='*70}")
            print(f"✅ {media_type.upper()} URL转换完成！")
            print(f"{'='*70}\n")
            return hosted_url
        else:
            print(f"❌ 上传失败")
            print(f"\n{'='*70}")
            print(f"❌ {media_type.upper()} URL转换失败")
            print(f"{'='*70}\n")
            raise Exception("无法上传到公共托管服务")
        
    except Exception as e:
        print(f"\n❌ 转换过程出错: {e}")
        import traceback
        traceback.print_exc()
        print(f"{'='*70}\n")
        raise e  # 抛出错误而不是返回原URL


# URL缓存，避免重复转换
_url_conversion_cache = {}

async def convert_media_url(url: str, media_type: str = 'image') -> str:
    """
    将媒体URL转换为公共可访问的URL（异步版本，带缓存）
    所有本地文件都上传到 uguu.se 等公共托管服务
    
    Args:
        url: 原始URL（本地 file:// 路径或 HTTP URL）
        media_type: 'image' 或 'video'
    
    Returns:
        公共可访问的 URL
    """
    # 检查缓存
    cache_key = f"{media_type}:{url}"
    if cache_key in _url_conversion_cache:
        print(f"💡 使用缓存的转换结果")
        return _url_conversion_cache[cache_key]
    
    # 在线程池中运行同步代码，避免阻塞事件循环
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, partial(_convert_media_url_sync, url, media_type))
    
    # 缓存结果
    _url_conversion_cache[cache_key] = result
    
    return result


async def convert_image_url(url: str) -> str:
    """转换图片URL的便捷方法（异步）"""
    return await convert_media_url(url, media_type='image')


async def convert_video_url(url: str) -> str:
    """转换视频URL的便捷方法（异步）"""
    return await convert_media_url(url, media_type='video')

