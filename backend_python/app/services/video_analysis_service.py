"""
视频分析服务 - 使用Qwen3多模态模型分析视频并生成脚本
"""
import base64
import mimetypes
from pathlib import Path
from openai import AsyncOpenAI
from ..config.settings import get_settings
from ..utils.media_converter import convert_video_url, convert_image_url

settings = get_settings()

# Qwen3 多模态配置
QWEN_API_BASE = 'https://api-inference.modelscope.cn/v1'
QWEN_API_KEY = 'ms-87e5db62-6257-48ce-ad4e-4c8ff59d0afa'
QWEN_MODEL = 'Qwen/Qwen3-VL-235B-A22B-Instruct'

# 视频大小限制
MAX_VIDEO_BASE64_MB = 8  # Base64方式最大8MB

class VideoAnalysisService:
    def __init__(self):
        self.client = AsyncOpenAI(base_url=QWEN_API_BASE, api_key=QWEN_API_KEY)
    
    def file_to_base64_uri(self, file_path: str) -> str:
        """将文件转换为Base64 Data URI"""
        ext = Path(file_path).suffix.lower()
        mime_types = {
            '.mp4': 'video/mp4',
            '.avi': 'video/x-msvideo',
            '.mov': 'video/quicktime',
            '.mkv': 'video/x-matroska',
            '.webm': 'video/webm',
        }
        mime_type = mime_types.get(ext, mimetypes.guess_type(file_path)[0] or 'video/mp4')
        
        with open(file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        return f"data:{mime_type};base64,{file_base64}"
    
    async def analyze_video(
        self,
        video_url: str,
        language: str = 'zh',
        image_url: str = None
    ) -> dict:
        """
        分析视频并提取脚本信息
        
        Args:
            video_url: 视频URL（可以是HTTP URL或Base64 Data URI）
            language: 目标语言 (zh: 中文, en: 英文)
            image_url: 可选的参考图片URL
        
        Returns:
            {
                "script": "视频脚本描述",
                "scenes": ["场景1", "场景2", ...],
                "summary": "视频概要",
                "key_moments": ["时间点1：事件", "时间点2：事件", ...]
            }
        """
        print(f"🎬 开始分析视频...")
        print(f"   语言: {language}")
        print(f"   视频URL: {video_url[:100]}...")
        if image_url:
            print(f"   参考图片: {image_url[:100]}...")
        
        try:
            # 转换媒体URL为Qwen可访问的格式
            print(f"  → 转换视频URL...")
            converted_video_url = await convert_video_url(video_url)
            print(f"  ✓ 视频URL转换完成: {converted_video_url[:100]}...")
            
            if image_url:
                print(f"  → 转换图片URL...")
                converted_image_url = await convert_image_url(image_url)
                print(f"  ✓ 图片URL转换完成: {converted_image_url[:100]}...")
            else:
                converted_image_url = None
            
            # 构建提示词
            if language == 'zh':
                if image_url:
                    prompt = """请详细分析这个视频和参考图片，提取以下信息：

1. **视频脚本**：完整描述视频的主要内容、场景、人物、动作、情节
2. **关键场景**：列出视频中的重要场景（至少3个）
3. **时间轴**：标记关键时刻（格式："MM:SS - 事件描述"）
4. **视觉元素**：描述画面风格、色彩、构图、氛围
5. **参考图片分析**：说明参考图片的视觉风格，以便生成类似风格的新视频

请用专业的电影脚本语言描述，详细且有画面感。"""
                else:
                    prompt = """请详细分析这个视频，提取以下信息：

1. **视频脚本**：完整描述视频的主要内容、场景、人物、动作、情节
2. **关键场景**：列出视频中的重要场景（至少3个）
3. **时间轴**：标记关键时刻（格式："MM:SS - 事件描述"）
4. **视觉元素**：描述画面风格、色彩、构图、氛围

请用专业的电影脚本语言描述，详细且有画面感。"""
            else:  # English
                if image_url:
                    prompt = """Please analyze this video and reference image in detail, extract the following information:

1. **Video Script**: Complete description of the main content, scenes, characters, actions, plot
2. **Key Scenes**: List important scenes in the video (at least 3)
3. **Timeline**: Mark key moments (format: "MM:SS - Event description")
4. **Visual Elements**: Describe the visual style, colors, composition, atmosphere
5. **Reference Image Analysis**: Explain the visual style of the reference image to generate similar style videos

Please use professional film script language, detailed and vivid."""
                else:
                    prompt = """Please analyze this video in detail, extract the following information:

1. **Video Script**: Complete description of the main content, scenes, characters, actions, plot
2. **Key Scenes**: List important scenes in the video (at least 3)
3. **Timeline**: Mark key moments (format: "MM:SS - Event description")
4. **Visual Elements**: Describe the visual style, colors, composition, atmosphere

Please use professional film script language, detailed and vivid."""
            
            # 构建消息内容
            content = [
                {'type': 'text', 'text': prompt},
                {'type': 'video_url', 'video_url': {'url': converted_video_url}}
            ]
            
            # 如果有参考图片，添加到消息中
            if converted_image_url:
                content.append({
                    'type': 'image_url',
                    'image_url': {'url': converted_image_url}
                })
            
            # 调用Qwen3 API (异步)
            response = await self.client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[{
                    'role': 'user',
                    'content': content
                }],
                stream=False  # 不使用流式，直接获取完整结果
            )
            
            # 解析结果
            result_text = response.choices[0].message.content
            print(f"✅ 视频分析完成")
            print(f"   结果长度: {len(result_text)} 字符")
            
            # 简单解析结果（可以根据实际返回格式优化）
            return {
                "success": True,
                "script": result_text,
                "summary": result_text[:500] + "..." if len(result_text) > 500 else result_text,
                "full_analysis": result_text,
                "language": language
            }
            
        except Exception as e:
            print(f"❌ 视频分析失败: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e)
            }
    
    async def generate_script_from_video_and_image(
        self,
        video_script: str,
        image_url: str,
        language: str = 'zh',
        video_type: str = None,
        duration: int = 15,
        aspect_ratio: str = '9:16'
    ) -> dict:
        """
        根据视频脚本和参考图片生成新的视频脚本
        
        Args:
            video_script: 原视频的脚本分析
            image_url: 参考图片URL
            language: 目标语言
            video_type: 视频类型
            duration: 时长
            aspect_ratio: 比例
        
        Returns:
            {
                "chinese": "中文脚本",
                "english": "英文脚本"
            }
        """
        print(f"📝 根据视频脚本和图片生成新脚本...")
        
        try:
            # 转换图片URL
            print(f"  → 转换图片URL...")
            converted_image_url = await convert_image_url(image_url)
            print(f"  ✓ 图片URL转换完成: {converted_image_url[:100]}...")
            
            # 构建提示词
            if language == 'zh':
                system_prompt = f"""你是专业的视频脚本创作大师。

**任务**：根据提供的原视频脚本分析和参考图片，创作一个全新的、类似风格的视频脚本。

**原视频脚本**：
{video_script}

**要求**：
1. 保持原视频的叙事节奏和情感基调
2. 结合参考图片的视觉元素（人物、场景、色彩、风格）
3. 创作适合 {duration}秒、{aspect_ratio} 比例的视频内容
4. 生成专业的Sora提示词，包含：
   - 场景描述
   - 人物动作
   - 镜头运动
   - 画面氛围
   - 视觉风格

**输出格式**：
1. 中文脚本：详细的中文描述（给用户看）
2. 英文脚本：专业的英文Sora提示词（发给AI生成）

请直接输出两个脚本，用"---"分隔。"""
            else:
                system_prompt = f"""You are a professional video script creator.

**Task**: Based on the provided original video script analysis and reference image, create a brand new video script in similar style.

**Original Video Script**:
{video_script}

**Requirements**:
1. Maintain the narrative rhythm and emotional tone of the original video
2. Incorporate visual elements from the reference image (characters, scenes, colors, style)
3. Create content suitable for {duration}s, {aspect_ratio} ratio video
4. Generate professional Sora prompts including:
   - Scene description
   - Character actions
   - Camera movement
   - Atmosphere
   - Visual style

**Output Format**:
1. Chinese script: Detailed Chinese description (for users)
2. English script: Professional English Sora prompt (for AI generation)

Please output both scripts directly, separated by "---"."""
            
            # 调用API (异步)
            response = await self.client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[{
                    'role': 'user',
                    'content': [
                        {'type': 'text', 'text': system_prompt},
                        {'type': 'image_url', 'image_url': {'url': converted_image_url}}
                    ]
                }],
                stream=False
            )
            
            result_text = response.choices[0].message.content
            print(f"✅ 新脚本生成完成")
            
            # 解析中英文脚本
            parts = result_text.split('---')
            if len(parts) >= 2:
                chinese_script = parts[0].strip()
                english_script = parts[1].strip()
            else:
                # 如果没有分隔符，尝试智能分割
                chinese_script = result_text
                english_script = result_text
            
            return {
                "success": True,
                "chinese": chinese_script,
                "english": english_script,
                "full_result": result_text
            }
            
        except Exception as e:
            print(f"❌ 脚本生成失败: {e}")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e),
                "chinese": video_script[:500],  # 降级：使用原脚本
                "english": video_script[:500]
            }


# 单例
video_analysis_service = VideoAnalysisService()

