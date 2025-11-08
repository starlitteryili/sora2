"""
Sora视频生成服务
"""
import httpx
import asyncio
import json
from typing import Callable, Dict, Any, Optional
from ..config.settings import get_settings

settings = get_settings()


class SoraService:
    """Sora视频生成服务"""
    
    def __init__(self):
        self.api_key = settings.SORA_API_KEY
        self.api_url = settings.SORA_API_HOST
    
    async def generate_video(
        self,
        params: Dict[str, Any],
        progress_callback: Callable[[Dict[str, Any]], None]
    ) -> None:
        """
        生成视频（流式SSE）
        
        Args:
            params: 视频生成参数
            progress_callback: 进度回调函数
        """
        if not self.api_key:
            raise Exception("Sora API密钥未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 构建请求数据（根据官方文档）
        request_data = {
            "model": "sora-2",
            "prompt": params.get("prompt"),
            "aspectRatio": params.get("aspectRatio", "9:16"),
            "duration": params.get("duration", 10),
            "size": params.get("size", "small"),
            "shutProgress": False
        }
        
        # 如果有参考图片，检查URL是否可靠
        image_url = params.get("url")
        if image_url:
            # 临时图床域名列表（Sora2可能无法访问）
            unreliable_domains = ['uguu.se', 'catbox.moe', '0x0.st', 'file.io', 'file://', 'localhost']
            
            # 检查是否为不可靠的URL
            is_unreliable = any(domain in image_url.lower() for domain in unreliable_domains)
            
            if is_unreliable:
                print(f"⚠️  检测到临时图床URL，Sora2可能无法访问: {image_url[:50]}...")
                print(f"💡 将使用纯文本模式生成（提示词已包含图片描述）")
                # 不传图片URL，让Sora2纯文本生成
            else:
                # 可靠的URL（如云存储服务）
                request_data["url"] = image_url
                print(f"🖼️ 使用参考图片: {image_url[:50]}...")
        
        print(f"🎬 Sora2开始生成视频: {params.get('prompt')[:50]}...")
        
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                # 使用流式响应
                async with client.stream(
                    "POST",
                    f"{self.api_url}/v1/video/sora-video",
                    json=request_data,
                    headers=headers
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            try:
                                progress_data = json.loads(data_str)
                                
                                # 打印进度
                                status = progress_data.get('status')
                                progress = progress_data.get('progress', 0)
                                
                                # 如果失败，打印详细错误信息
                                if status == 'failed':
                                    error = progress_data.get('error', '未知错误')
                                    failure_reason = progress_data.get('failure_reason', '未知原因')
                                    print(f"❌ Sora2生成失败:")
                                    print(f"   错误: {error}")
                                    print(f"   原因: {failure_reason}")
                                    print(f"   完整响应: {progress_data}")
                                else:
                                    print(f"📊 Sora2进度: {progress}% - {status}")
                                
                                # 调用进度回调
                                await progress_callback(progress_data)
                                
                                # 如果完成或失败，退出循环
                                if status in ['succeeded', 'failed']:
                                    break
                                    
                            except json.JSONDecodeError:
                                continue
                    
        except httpx.HTTPStatusError as e:
            error_msg = f"Sora API请求失败: {e.response.status_code}"
            print(f"❌ {error_msg}")
            await progress_callback({
                "id": "unknown",
                "status": "failed",
                "progress": 0,
                "error": error_msg,
                "failure_reason": "api_error"
            })
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Sora2视频生成失败: {str(e)}"
            print(f"❌ {error_msg}")
            await progress_callback({
                "id": "unknown",
                "status": "failed",
                "progress": 0,
                "error": error_msg,
                "failure_reason": "unknown_error"
            })
            raise Exception(error_msg)
    
    async def submit_video_task(
        self,
        prompt: str,
        image_url: Optional[str] = None,
        aspect_ratio: str = "9:16",
        duration: int = 10,
        size: str = "small"
    ) -> Dict[str, Any]:
        """
        提交视频生成任务（立即返回任务ID）
        
        Args:
            prompt: 提示词
            image_url: 参考图片URL（可选）
            aspect_ratio: 视频比例
            duration: 视频时长（秒）
            size: 视频清晰度
            
        Returns:
            包含任务ID的字典
        """
        if not self.api_key:
            raise Exception("Sora API密钥未配置")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 构建请求数据
        request_data = {
            "model": "sora-2",
            "prompt": prompt,
            "aspectRatio": aspect_ratio,
            "duration": duration,
            "size": size,
            "webHook": "-1",  # 立即返回ID，不使用流式响应
            "shutProgress": False
        }
        
        # 如果有参考图片
        if image_url:
            request_data["url"] = image_url
        
        print(f"🎬 提交Sora2任务: {prompt[:50]}...")
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_url}/v1/video/sora-video",
                    json=request_data,
                    headers=headers
                )
                response.raise_for_status()
                
                result = response.json()
                
                if result.get("code") == 0:
                    task_id = result.get("data", {}).get("id")
                    print(f"   ✓ 任务已提交，ID: {task_id}")
                    return {
                        "success": True,
                        "task_id": task_id,
                        "status": "pending",
                        "message": "任务已提交到Sora2队列"
                    }
                else:
                    error_msg = result.get("msg", "未知错误")
                    print(f"   ✗ 提交失败: {error_msg}")
                    return {
                        "success": False,
                        "error": error_msg,
                        "status": "failed"
                    }
                    
        except httpx.HTTPStatusError as e:
            error_msg = f"Sora API请求失败: {e.response.status_code}"
            print(f"❌ {error_msg}")
            try:
                error_detail = e.response.json()
                print(f"   详细信息: {error_detail}")
            except:
                pass
            return {
                "success": False,
                "error": error_msg,
                "status": "failed"
            }
        except Exception as e:
            error_msg = f"提交任务失败: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "status": "failed"
            }


# 创建全局实例
sora_service = SoraService()

