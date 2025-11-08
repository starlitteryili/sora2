"""
AI提示词优化服务
"""
import httpx
from typing import Dict, Optional
from ..config.settings import get_settings

settings = get_settings()


class AIOptimizeService:
    """AI提示词优化服务"""
    
    async def optimize_prompt(self, prompt: str) -> Dict[str, str]:
        """
        优化提示词
        
        Args:
            prompt: 原始提示词
            
        Returns:
            优化结果字典，包含optimizedPrompt和source
        """
        # 尝试使用书生大模型
        if settings.INTERNLM_API_KEY:
            try:
                result = await self._optimize_with_internlm(prompt)
                if result:
                    return {
                        "optimizedPrompt": result,
                        "source": "internlm"
                    }
            except Exception as e:
                print(f"⚠️ 书生大模型优化失败: {e}")
        
        # 尝试使用ModelScope
        if settings.MODELSCOPE_API_KEY:
            try:
                result = await self._optimize_with_modelscope(prompt)
                if result:
                    return {
                        "optimizedPrompt": result,
                        "source": "modelscope"
                    }
            except Exception as e:
                print(f"⚠️ ModelScope优化失败: {e}")
        
        # 如果所有API都失败，返回原始提示词
        print("ℹ️ AI优化服务不可用，返回原始提示词")
        return {
            "optimizedPrompt": prompt,
            "source": "fallback"
        }
    
    async def _optimize_with_internlm(self, prompt: str) -> Optional[str]:
        """使用书生大模型优化"""
        url = "https://api.internlm.ai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.INTERNLM_API_KEY}",
            "Content-Type": "application/json"
        }
        
        system_prompt = """你是一个专业的视频生成提示词优化专家。请将用户输入的简短描述扩展成详细、专业的视频生成提示词。

要求：
1. 保持原意，但添加更多视觉细节
2. 包含场景、光照、氛围、运镜等元素
3. 使用专业的电影术语
4. 控制在150字以内
5. 只返回优化后的提示词，不要有其他解释"""

        data = {
            "model": "internlm2.5-latest",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
    
    async def _optimize_with_modelscope(self, prompt: str) -> Optional[str]:
        """使用ModelScope优化"""
        url = "https://api.modelscope.cn/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.MODELSCOPE_API_KEY}",
            "Content-Type": "application/json"
        }
        
        system_prompt = """你是一个专业的视频生成提示词优化专家。请将用户输入的简短描述扩展成详细、专业的视频生成提示词。

要求：
1. 保持原意，但添加更多视觉细节
2. 包含场景、光照、氛围、运镜等元素
3. 使用专业的电影术语
4. 控制在150字以内
5. 只返回优化后的提示词，不要有其他解释"""

        data = {
            "model": "qwen-turbo",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()


# 创建全局实例
ai_optimize_service = AIOptimizeService()

