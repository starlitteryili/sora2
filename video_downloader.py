#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
在线视频下载工具
支持B站、抖音等主流平台
"""

import os
import sys
import subprocess
import tempfile
from urllib.parse import urlparse, parse_qs

def download_video(url, output_dir=None):
    """
    下载在线视频到本地
    支持B站、YouTube、抖音等
    """
    if not output_dir:
        output_dir = tempfile.gettempdir()
    
    print(f"\n📥 正在下载视频...")
    print(f"🔗 URL: {url}")
    print(f"📁 保存目录: {output_dir}")
    
    # 检测是否安装了yt-dlp（推荐）或youtube-dl
    downloader = None
    try:
        subprocess.run(['yt-dlp', '--version'], capture_output=True, check=True)
        downloader = 'yt-dlp'
    except:
        try:
            subprocess.run(['youtube-dl', '--version'], capture_output=True, check=True)
            downloader = 'youtube-dl'
        except:
            print("\n❌ 未安装视频下载工具！")
            print("\n请安装 yt-dlp（推荐）：")
            print("  pip install yt-dlp")
            print("\n或安装 youtube-dl：")
            print("  pip install youtube-dl")
            return None
    
    print(f"✓ 使用下载工具: {downloader}")
    
    # 构建下载命令
    output_template = os.path.join(output_dir, '%(title)s.%(ext)s')
    
    cmd = [
        downloader,
        url,
        '-o', output_template,
        '--no-playlist',  # 不下载播放列表
        '--merge-output-format', 'mp4',  # 合并为mp4
        '--quiet',  # 安静模式
        '--progress',  # 显示进度
    ]
    
    # 针对特定平台的优化
    if 'douyin.com' in url:
        cmd.extend(['--user-agent', 'Mozilla/5.0'])
    
    # 添加通用header
    cmd.extend(['--user-agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'])
    
    try:
        print(f"\n⏬ 开始下载...\n")
        result = subprocess.run(cmd, capture_output=False, text=True)
        
        if result.returncode == 0:
            # 查找下载的文件
            import glob
            files = glob.glob(os.path.join(output_dir, '*.mp4'))
            if files:
                # 返回最新的文件
                latest_file = max(files, key=os.path.getctime)
                print(f"\n✓ 下载成功: {os.path.basename(latest_file)}")
                return latest_file
        
        print(f"\n❌ 下载失败")
        return None
        
    except Exception as e:
        print(f"\n❌ 下载出错: {str(e)}")
        return None

def main():
    """命令行使用"""
    if len(sys.argv) < 2:
        print("使用方法：")
        print("  python video_downloader.py <视频URL>")
        print("\n支持的平台：")
        print("  - 哔哩哔哩 (bilibili.com)")
        print("  - 抖音 (douyin.com)")
        print("  - YouTube")
        print("  - 等主流视频网站")
        sys.exit(1)
    
    url = sys.argv[1]
    video_file = download_video(url)
    
    if video_file:
        print(f"\n✅ 视频已保存到: {video_file}")
        print(f"\n💡 现在可以使用以下命令分析：")
        print(f'  python multimodal_analyzer.py "{video_file}"')
    else:
        print("\n❌ 视频下载失败")

if __name__ == "__main__":
    main()

