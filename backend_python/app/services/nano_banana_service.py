"""
Nano Banana图片生成服务
"""
import httpx
import json
from typing import Optional, List, Callable, Dict
from ..config.settings import get_settings

settings = get_settings()


class NanoBananaService:
    """Nano Banana图片生成服务类"""
    
    def __init__(self):
        self.api_url = "https://grsai.dakka.com.cn/v1/draw/nano-banana"
        self.api_key = settings.SORA_API_KEY
    
    async def generate_image(
        self,
        prompt: str,
        aspect_ratio: str = "auto",
        reference_urls: List[str] = None,
        progress_callback: Callable[[Dict], None] = None
    ) -> Dict:
        """
        生成图片（SSE流式）
        
        Args:
            prompt: 提示词
            aspect_ratio: 图片比例 (auto, 1:1, 16:9, 9:16, 4:3, 3:4, etc.)
            reference_urls: 参考图片URL列表
            progress_callback: 进度回调函数
        
        Returns:
            生成结果 {"id": "xxx", "url": "https://...", "status": "succeeded"}
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "nano-banana-fast",
            "prompt": prompt,
            "aspectRatio": aspect_ratio,
            "urls": reference_urls or [],
            "shutProgress": False
        }
        
        print(f"🎨 Nano Banana生成图片: {prompt[:50]}...")
        
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                async with client.stream("POST", self.api_url, json=data, headers=headers) as response:
                    response.raise_for_status()
                    
                    result_data = None
                    first_line = None
                    
                    async for line in response.aiter_lines():
                        # 保存第一行用于错误检测
                        if first_line is None:
                            first_line = line
                            
                            # 检查是否是错误响应（非SSE格式）
                            if not line.startswith("data: ") and line.strip():
                                try:
                                    error_obj = json.loads(line)
                                    if error_obj.get('code') == -1:
                                        raise Exception(f"Nano Banana API错误: {error_obj.get('msg', '未知错误')}")
                                except json.JSONDecodeError:
                                    pass
                        
                        if line.startswith("data: "):
                            data_str = line[6:]
                            try:
                                progress_data = json.loads(data_str)
                                result_data = progress_data
                                
                                if progress_callback:
                                    await progress_callback(progress_data)
                                
                                # 打印进度
                                status = progress_data.get('status')
                                progress = progress_data.get('progress', 0)
                                print(f"📊 Nano Banana进度: {progress}% - {status}")
                                
                                # 如果完成或失败，退出循环
                                if status in ['succeeded', 'failed']:
                                    break
                                    
                            except json.JSONDecodeError:
                                continue
                    
                    if result_data and result_data.get('status') == 'succeeded':
                        image_url = result_data['results'][0]['url']
                        print(f"✅ Nano Banana图片生成成功: {image_url}")
                        return {
                            "id": result_data['id'],
                            "url": image_url,
                            "status": "succeeded",
                            "progress": 100
                        }
                    elif result_data and result_data.get('status') == 'failed':
                        error = result_data.get('error', '生成失败')
                        raise Exception(f"Nano Banana生成失败: {error}")
                    else:
                        raise Exception("Nano Banana未返回有效结果")
                        
        except httpx.HTTPStatusError as e:
            error_msg = f"Nano Banana API请求失败: {e.response.status_code}"
            print(f"❌ {error_msg}")
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Nano Banana图片生成失败: {str(e)}"
            print(f"❌ {error_msg}")
            raise Exception(error_msg)
    
    async def generate_image_for_video(
        self,
        prompt: str,
        aspect_ratio: str = "9:16"
    ) -> str:
        """
        为视频生成图片（T2I2V流程）
        简化版，直接返回图片URL
        
        Args:
            prompt: 提示词
            aspect_ratio: 图片比例
        
        Returns:
            图片URL
        """
        result = await self.generate_image(
            prompt=prompt,
            aspect_ratio=aspect_ratio
        )
        return result['url']


# 创建全局实例
nano_banana_service = NanoBananaService()

