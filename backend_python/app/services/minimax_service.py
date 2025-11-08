"""
MiniMax-M2 服务 - 主控对话智能体
"""
from openai import OpenAI
from typing import List, Dict, Any, Optional, AsyncIterator
import json

class MiniMaxService:
    def __init__(self):
        self.api_base = "https://api-inference.modelscope.cn/v1"
        self.api_key = "ms-87e5db62-6257-48ce-ad4e-4c8ff59d0afa"
        self.model = "deepseek-ai/DeepSeek-V3.1"
        self.client = OpenAI(base_url=self.api_base, api_key=self.api_key)
    
    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 1.0
    ) -> AsyncIterator[Dict]:
        """
        流式对话
        """
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "stream": True,
                "temperature": temperature
            }
            
            if tools:
                kwargs["tools"] = tools
            
            stream = self.client.chat.completions.create(**kwargs)
            
            for chunk in stream:
                delta = chunk.choices[0].delta
                
                # 文本内容
                if delta.content:
                    yield {
                        "type": "content",
                        "content": delta.content
                    }
                
                # 工具调用
                if hasattr(delta, 'tool_calls') and delta.tool_calls:
                    for tool_call in delta.tool_calls:
                        yield {
                            "type": "tool_call",
                            "tool_call": {
                                "id": tool_call.id,
                                "function": {
                                    "name": tool_call.function.name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        }
                
                # 结束标记
                if chunk.choices[0].finish_reason:
                    yield {
                        "type": "finish",
                        "reason": chunk.choices[0].finish_reason
                    }
                    
        except Exception as e:
            print(f"❌ MiniMax对话失败: {e}")
            yield {
                "type": "error",
                "error": str(e)
            }
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 1.0
    ) -> Dict:
        """
        非流式对话
        """
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature
            }
            
            if tools:
                kwargs["tools"] = tools
            
            response = self.client.chat.completions.create(**kwargs)
            message = response.choices[0].message
            
            result = {
                "content": message.content,
                "tool_calls": []
            }
            
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tool_call in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tool_call.id,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": json.loads(tool_call.function.arguments)
                        }
                    })
            
            return result
            
        except Exception as e:
            print(f"❌ MiniMax对话失败: {e}")
            return {
                "error": str(e),
                "content": None,
                "tool_calls": []
            }


# 单例
minimax_service = MiniMaxService()

