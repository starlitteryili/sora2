#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
在线视频智能分析工具
支持直接URL分析和uguu.se中转两种模式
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
    """获取视频的直接下载URL"""
    try:
        cmd = [
            'yt-dlp',
            video_url,
            '--get-url',
            '--no-playlist',
            '--format', 'best[ext=mp4][height<=720]/best[ext=mp4]/best',
            '--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            '--no-check-certificates',
            '--geo-bypass',
            '--no-warnings',
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0 and result.stdout.strip():
            direct_url = result.stdout.strip().split('\n')[0]
            return direct_url
        
        return None
        
    except Exception as e:
        print(f"  ✗ 获取直接URL失败: {str(e)}")
        return None


def analyze_video_direct(direct_url, prompt):
    """
    直接使用视频URL分析（不上传）
    适用于YouTube等公开平台
    """
    print(f"\n🤖 尝试直接URL分析...")
    print(f"  💡 直接使用视频链接进行分析（无需中转）")
    
    try:
        client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)
        
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {'type': 'video_url', 'video_url': {'url': direct_url}}
                ]
            }],
            stream=True
        )
        
        print(f"\n✅ 直接分析成功！\n")
        print("="*70)
        print("📝 分析结果：\n")
        
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n{'='*70}")
        return result_text
        
    except Exception as e:
        error_msg = str(e)
        print(f"  ✗ 直接分析失败: {error_msg[:200]}")
        return None


def stream_upload_to_uguu(direct_url, video_url):
    """流式传输到uguu.se"""
    print(f"\n📤 尝试上传到uguu.se中转...")
    print(f"  ⚡ 流式传输模式（无需本地存储）")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Referer': video_url
        }
        
        print(f"  → 开始流式下载和上传...")
        
        with requests.get(direct_url, headers=headers, stream=True, timeout=300) as r:
            r.raise_for_status()
            
            total_size = int(r.headers.get('content-length', 0))
            if total_size:
                print(f"  → 视频大小: {total_size / 1024 / 1024:.2f} MB")
            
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
            print(f"  ✓ 上传成功")
            print(f"  📎 uguu.se URL: {uguu_url}")
            return uguu_url
        else:
            print(f"  ✗ uguu.se响应失败")
            return None
            
    except Exception as e:
        print(f"  ✗ 上传失败: {str(e)}")
        return None


def analyze_video_via_uguu(uguu_url, prompt):
    """通过uguu.se URL分析视频"""
    print(f"\n🤖 使用uguu.se链接分析...")
    
    try:
        client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)
        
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
        
        print(f"\n✅ 分析成功！\n")
        print("="*70)
        print("📝 分析结果：\n")
        
        result_text = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end='', flush=True)
                result_text += content
        
        print(f"\n{'='*70}")
        return result_text
        
    except Exception as e:
        print(f"\n❌ 分析失败: {str(e)}")
        return None


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("=" * 70)
        print("🎬 在线视频智能分析工具")
        print("=" * 70)
        print("\n使用方法:")
        print("  python analyze_online_video.py <视频URL> [自定义提示词]")
        print("\n支持的平台:")
        print("  ✅ YouTube (直接分析)")
        print("  ✅ Twitter (直接分析)")
        print("  ⚠️ Bilibili (可能需要中转)")
        print("  ⚠️ 抖音 (需要登录cookies)")
        print("\n示例:")
        print('  python analyze_online_video.py https://www.youtube.com/watch?v=xxxxx')
        print('  python analyze_online_video.py https://www.bilibili.com/video/BVxxxxx/')
        print('  python analyze_online_video.py <URL> "分析视频中的技术要点"')
        sys.exit(1)
    
    video_url = sys.argv[1]
    custom_prompt = sys.argv[2] if len(sys.argv) > 2 else None
    
    prompt = custom_prompt or """请详细分析这个视频的内容，包括：
1. 视频主题和核心观点
2. 关键场景和重要信息
3. 时间线和重点内容
4. 总结和要点"""
    
    print("\n" + "="*70)
    print("🎬 在线视频分析流程")
    print("="*70)
    print(f"🔗 原始URL: {video_url}")
    print(f"💬 分析提示: {prompt[:50]}...")
    
    # 步骤1: 获取直接视频URL
    print(f"\n{'='*70}")
    print("🔍 步骤1: 解析视频URL...")
    direct_url = get_direct_video_url(video_url)
    
    if not direct_url:
        print(f"  ✗ 无法获取视频链接")
        print(f"\n❌ 视频处理失败")
        sys.exit(1)
    
    print(f"  ✓ 获取直接链接成功")
    print(f"  📎 直接链接: {direct_url[:80]}...")
    
    # 步骤2: 智能选择分析方式
    print(f"\n{'='*70}")
    print("🎯 步骤2: 选择最佳分析方式...")
    
    # 对于YouTube等公开平台，优先直接分析
    if 'youtube.com' in video_url or 'youtu.be' in video_url or 'twitter.com' in video_url or 'x.com' in video_url:
        print(f"  💡 检测到公开平台 (YouTube/Twitter)")
        print(f"  ⚡ 使用直接URL分析模式（最快）")
        
        result = analyze_video_direct(direct_url, prompt)
        
        if result:
            print(f"\n{'='*70}")
            print("✅ 分析完成！")
            print("="*70)
            return
        
        print(f"\n  → 直接分析失败，尝试uguu.se中转...")
    else:
        print(f"  💡 检测到其他平台 (Bilibili/抖音等)")
        print(f"  📤 使用uguu.se中转模式")
    
    # 步骤3: 通过uguu.se中转
    print(f"\n{'='*70}")
    print("🔄 步骤3: 上传到uguu.se...")
    uguu_url = stream_upload_to_uguu(direct_url, video_url)
    
    if not uguu_url:
        print(f"\n❌ 视频上传失败，无法继续分析")
        sys.exit(1)
    
    # 步骤4: 分析
    print(f"\n{'='*70}")
    print("🎯 步骤4: 开始分析...")
    result = analyze_video_via_uguu(uguu_url, prompt)
    
    if result:
        print(f"\n{'='*70}")
        print("✅ 分析完成！")
        print("="*70)
    else:
        print(f"\n❌ 分析失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
