"""
视频编辑服务 - 自动剪辑、分割、合并视频
"""
import os
import subprocess
from typing import List, Tuple
from pathlib import Path

class VideoEditorService:
    """
    视频编辑工具集
    使用 FFmpeg 实现高效视频处理
    """
    
    def __init__(self):
        self.ffmpeg_path = "ffmpeg"  # 假设ffmpeg在PATH中
    
    async def get_video_duration(self, video_path: str) -> float:
        """获取视频时长（秒）"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                video_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            duration = float(result.stdout.strip())
            return duration
        except Exception as e:
            print(f"❌ 获取视频时长失败: {e}")
            return 0.0
    
    async def split_video_into_clips(
        self,
        video_path: str,
        clip_duration: int = 15,
        output_dir: str = None
    ) -> List[str]:
        """
        将长视频分割成多个短视频片段
        
        Args:
            video_path: 输入视频路径
            clip_duration: 每个片段的时长（秒）
            output_dir: 输出目录
        
        Returns:
            分割后的视频文件路径列表
        """
        try:
            print(f"🎬 开始分割视频: {video_path}")
            print(f"   片段时长: {clip_duration}秒")
            
            # 获取总时长
            total_duration = await self.get_video_duration(video_path)
            print(f"   视频总时长: {total_duration}秒")
            
            if total_duration == 0:
                return []
            
            # 计算片段数量
            num_clips = int(total_duration / clip_duration) + (1 if total_duration % clip_duration > 0 else 0)
            print(f"   将分割为: {num_clips} 个片段")
            
            # 创建输出目录
            if output_dir is None:
                output_dir = os.path.join(os.path.dirname(video_path), f"clips_{Path(video_path).stem}")
            
            os.makedirs(output_dir, exist_ok=True)
            
            # 分割视频
            output_files = []
            for i in range(num_clips):
                start_time = i * clip_duration
                output_file = os.path.join(output_dir, f"clip_{i+1:03d}.mp4")
                
                cmd = [
                    self.ffmpeg_path,
                    '-i', video_path,
                    '-ss', str(start_time),
                    '-t', str(clip_duration),
                    '-c', 'copy',  # 使用复制模式，速度快
                    '-avoid_negative_ts', '1',
                    '-y',  # 覆盖已存在文件
                    output_file
                ]
                
                print(f"   → 正在生成片段 {i+1}/{num_clips}...")
                subprocess.run(cmd, capture_output=True, check=True)
                output_files.append(output_file)
            
            print(f"✅ 视频分割完成，共 {len(output_files)} 个片段")
            return output_files
            
        except Exception as e:
            print(f"❌ 视频分割失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    async def merge_videos(
        self,
        video_paths: List[str],
        output_path: str
    ) -> str:
        """
        合并多个视频文件
        
        Args:
            video_paths: 输入视频路径列表
            output_path: 输出视频路径
        
        Returns:
            合并后的视频路径
        """
        try:
            print(f"🎬 开始合并视频: {len(video_paths)} 个文件")
            
            # 创建文件列表
            list_file = output_path + ".txt"
            with open(list_file, 'w', encoding='utf-8') as f:
                for path in video_paths:
                    # FFmpeg文件列表格式
                    f.write(f"file '{os.path.abspath(path)}'\n")
            
            # 合并视频
            cmd = [
                self.ffmpeg_path,
                '-f', 'concat',
                '-safe', '0',
                '-i', list_file,
                '-c', 'copy',
                '-y',
                output_path
            ]
            
            subprocess.run(cmd, capture_output=True, check=True)
            
            # 清理临时文件
            os.remove(list_file)
            
            print(f"✅ 视频合并完成: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ 视频合并失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    async def extract_key_frames(
        self,
        video_path: str,
        num_frames: int = 5,
        output_dir: str = None
    ) -> List[str]:
        """
        提取视频关键帧
        
        Args:
            video_path: 输入视频路径
            num_frames: 提取帧数
            output_dir: 输出目录
        
        Returns:
            关键帧图片路径列表
        """
        try:
            print(f"🎬 提取视频关键帧: {video_path}")
            
            if output_dir is None:
                output_dir = os.path.join(os.path.dirname(video_path), f"frames_{Path(video_path).stem}")
            
            os.makedirs(output_dir, exist_ok=True)
            
            # 获取视频时长
            duration = await self.get_video_duration(video_path)
            
            # 计算帧间隔
            interval = duration / (num_frames + 1)
            
            frame_paths = []
            for i in range(1, num_frames + 1):
                timestamp = interval * i
                output_file = os.path.join(output_dir, f"frame_{i:03d}.jpg")
                
                cmd = [
                    self.ffmpeg_path,
                    '-ss', str(timestamp),
                    '-i', video_path,
                    '-frames:v', '1',
                    '-q:v', '2',  # 高质量
                    '-y',
                    output_file
                ]
                
                subprocess.run(cmd, capture_output=True, check=True)
                frame_paths.append(output_file)
            
            print(f"✅ 提取关键帧完成: {len(frame_paths)} 帧")
            return frame_paths
            
        except Exception as e:
            print(f"❌ 提取关键帧失败: {e}")
            return []
    
    async def analyze_video_scenes(
        self,
        video_path: str
    ) -> List[Tuple[float, float]]:
        """
        分析视频场景切换点
        
        Returns:
            场景时间区间列表 [(start1, end1), (start2, end2), ...]
        """
        try:
            print(f"🎬 分析视频场景: {video_path}")
            
            # 使用FFmpeg场景检测
            cmd = [
                self.ffmpeg_path,
                '-i', video_path,
                '-filter:v', 'select=gt(scene\\,0.3),showinfo',
                '-f', 'null',
                '-'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, stderr=subprocess.STDOUT)
            
            # 解析场景切换时间点
            scene_times = []
            for line in result.stdout.split('\n'):
                if 'pts_time' in line:
                    # 提取时间戳
                    try:
                        time_str = line.split('pts_time:')[1].split()[0]
                        scene_times.append(float(time_str))
                    except:
                        pass
            
            # 转换为时间区间
            scenes = []
            if scene_times:
                scenes.append((0, scene_times[0]))
                for i in range(len(scene_times) - 1):
                    scenes.append((scene_times[i], scene_times[i+1]))
                
                # 添加最后一个场景
                duration = await self.get_video_duration(video_path)
                if duration > 0:
                    scenes.append((scene_times[-1], duration))
            
            print(f"✅ 场景分析完成: {len(scenes)} 个场景")
            return scenes
            
        except Exception as e:
            print(f"❌ 场景分析失败: {e}")
            return []


# 单例
video_editor_service = VideoEditorService()

