#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从在线视频URL直接上传到uguu.se并分析
无需在本地保存
"""

import sys
import os
import subprocess
import tempfile
import requests
from openai import OpenAI

API_BASE_URL = 'https://api-inference.modelscope.cn/v1'
API_KEY = 'ms-87e5db62-6257-48ce-ad4e-4c8ff59d0afa'
MODEL_NAME = 'Qwen/Qwen3-VL-235B-A22B-Instruct'

def get_direct_video_url(video_url):
    """
    获取视频的直接下载URL（不下载文件）
    """
    try:
        cmd = [
            'yt-dlp',
            video_url,
            '--get-url',
            '--no-playlist',
            '--format', 'best[ext=mp4]/best',
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            '--no-check-certificates',
            '--geo-bypass',
            '--no-warnings',
        ]
        
        # 针对不同平台的特殊处理
        if 'douyin.com' in video_url or 'v.douyin.com' in video_url:
            # 抖音不使用cookies，使用其他方式
            pass
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0 and result.stdout.strip():
            direct_url = result.stdout.strip().split('\n')[0]
            return direct_url
        
        return None
        
    except Exception as e:
        print(f"  ✗ 获取直接URL失败: {str(e)}")
        return None

def stream_upload_to_uguu(video_url, direct_url):
    """
    流式传输：直接从源站传输到uguu.se，不保存到本地
    """
    print(f"\n📤 使用流式传输上传到uguu.se...")
    print(f"  ⚡ 直接传输模式（无需本地存储）")
    
    try:
        # 使用requests流式下载
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': video_url
        }
        
        print(f"  → 开始流式下载和上传...")
        
        # 流式下载视频
        with requests.get(direct_url, headers=headers, stream=True, timeout=300) as r:
            r.raise_for_status()
            
            # 获取文件大小（如果有）
            total_size = int(r.headers.get('content-length', 0))
            if total_size:
                print(f"  → 视频大小: {total_size / 1024 / 1024:.2f} MB")
            
            # 直接上传到uguu.se（边下载边上传）
            files = {'files[]': ('video.mp4', r.raw, 'video/mp4')}
            upload_response = requests.post(
                'https://uguu.se/upload',
                files=files,
                timeout=600
            )
        
        upload_response.raise_for_status()
        json_response = upload_response.json()
        
        if json_response.get('success'):
            uguu_url = json_response['files'][0]['url']
            print(f"  ✓ 流式上传成功")
            print(f"  📎 uguu.se URL: {uguu_url}")
            return uguu_url
        else:
            print(f"  ✗ uguu.se响应失败")
            return None
            
    except Exception as e:
        print(f"  ✗ 流式上传失败: {str(e)}")
        return None

def download_and_upload_video(video_url):
    """
    智能选择：优先流式传输，失败则下载后上传
    """
    print(f"\n{'='*70}")
    print(f"🎬 在线视频分析流程")
    print(f"{'='*70}")
    print(f"🔗 原始URL: {video_url}\n")
    
    # 步骤1: 获取视频直接URL
    print("🔍 步骤1: 解析视频URL...")
    direct_url = get_direct_video_url(video_url)
    
    if direct_url:
        print(f"  ✓ 获取直接下载链接成功")
        
        # 步骤2: 流式传输到uguu.se（无需本地存储）
        uguu_url = stream_upload_to_uguu(video_url, direct_url)
        
        if uguu_url:
            return uguu_url
        
        print(f"\n  💡 流式上传失败，尝试本地下载方式...")
    else:
        print(f"  → 无法获取直接链接，使用本地下载方式...")
    
    # 备选方案：下载到本地后上传
    print(f"\n⏬ 步骤2: 下载视频到本地...")
    temp_dir = tempfile.gettempdir()
    output_template = os.path.join(temp_dir, '%(title)s.%(ext)s')
    
    try:
        cmd = [
            'yt-dlp',
            video_url,
            '-o', output_template,
            '--no-playlist',
            '--merge-output-format', 'mp4',
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            '--referer', 'https://www.bilibili.com/',
            '--add-header', 'Accept:text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            '--add-header', 'Accept-Language:zh-CN,zh;q=0.9,en;q=0.8',
            '--print', 'after_move:filepath',
            '--no-check-certificates',
            '--geo-bypass',
        ]
        
        if 'douyin.com' in video_url or 'v.douyin.com' in video_url:
            # 抖音特殊处理：不使用cookies
            pass
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            print(f"  ✗ 下载失败")
            if result.stderr:
                print(f"  错误: {result.stderr[:500]}")
            return None
        
        # 查找下载的文件
        output_lines = result.stdout.strip().split('\n')
        temp_video = None
        for line in output_lines:
            line = line.strip()
            if line and os.path.exists(line):
                temp_video = line
                break
        
        if not temp_video or not os.path.exists(temp_video):
            print(f"  ✗ 无法找到下载的文件")
            return None
        
        file_size_mb = os.path.getsize(temp_video) / (1024 * 1024)
        print(f"  ✓ 下载完成 ({file_size_mb:.2f} MB)")
        
    except Exception as e:
        print(f"  ✗ 下载出错: {str(e)}")
        return None
    
    # 步骤3: 上传到uguu.se
    print(f"\n📤 步骤3: 上传到uguu.se...")
    
    try:
        with open(temp_video, 'rb') as f:
            files = {'files[]': ('video.mp4', f, 'video/mp4')}
            response = requests.post(
                'https://uguu.se/upload',
                files=files,
                timeout=600
            )
        
        response.raise_for_status()
        json_response = response.json()
        
        if json_response.get('success'):
            uguu_url = json_response['files'][0]['url']
            print(f"  ✓ 上传成功")
            print(f"  📎 uguu.se URL: {uguu_url}")
            
            # 删除临时文件
            try:
                os.remove(temp_video)
                print(f"  ✓ 临时文件已清理")
            except:
                pass
            
            return uguu_url
        else:
            print(f"  ✗ 上传失败")
            return None
            
    except Exception as e:
        print(f"  ✗ 上传出错: {str(e)}")
        try:
            os.remove(temp_video)
        except:
            pass
        return None

def analyze_video_url(uguu_url, prompt=None):
    """
    分析uguu.se上的视频
    """
    print(f"\n🤖 步骤3: AI分析视频...")
    
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    if not prompt:
        prompt = '请详细分析这个视频的内容，包括：\n1. 视频主题和核心观点\n2. 关键场景和重要信息\n3. 时间线和重点内容\n4. 总结和要点'
    
    print(f"💬 分析提示: {prompt}")
    print(f"{'='*70}\n")
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {'type': 'video_url', 'video_url': {'url': uguu_url}}
                ]
            }],
            stream=True
        )
        
        print("\n===== 视频分析结果 =====\n")
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n\n{'='*70}")
        return result_text
        
    except Exception as e:
        print(f"\n❌ 分析失败: {str(e)}")
        return None

def main():
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python analyze_url_video.py <视频URL>")
        print("\n支持的平台:")
        print("  - 哔哩哔哩 (bilibili.com)")
        print("  - 抖音 (douyin.com)")  
        print("  - YouTube")
        print("  - 等主流视频网站")
        print("\n示例:")
        print('  python analyze_url_video.py https://www.bilibili.com/video/BV12is1zQELH/')
        sys.exit(1)
    
    video_url = sys.argv[1]
    
    # 下载并上传
    uguu_url = download_and_upload_video(video_url)
    
    if not uguu_url:
        print("\n❌ 视频处理失败")
        sys.exit(1)
    
    # 分析
    result = analyze_video_url(uguu_url)
    
    if result:
        print("\n\n✅ 分析完成!")
        
        # 保存结果
        save = input("\n是否保存结果到文件？(y/n): ")
        if save.lower() == 'y':
            output_file = "video_analysis_result.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"原始URL: {video_url}\n")
                f.write(f"uguu.se URL: {uguu_url}\n")
                f.write("="*70 + "\n\n")
                f.write(result)
            print(f"✓ 已保存到: {output_file}")
    else:
        print("\n❌ 分析失败")

if __name__ == "__main__":
    main()

