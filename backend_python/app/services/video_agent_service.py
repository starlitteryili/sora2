"""
视频创作智能体服务
使用 MiniMax2 作为主控模型，协调多个工具完成视频创作任务
"""
from typing import List, Dict, Any, Optional, AsyncIterator
import json
from .minimax_service import minimax_service
from .video_analysis_service import video_analysis_service
from .video_editor_service import video_editor_service
from .gemini_service import gemini_service

class VideoCreationAgent:
    """
    视频创作智能体
    
    功能：
    1. 与用户多轮对话，收集需求
    2. 分析用户上传的视频和图片
    3. 生成或优化视频脚本
    4. 自动剪辑视频
    5. 批量或单个生成视频
    """
    
    def __init__(self):
        self.system_prompt = """你是一个专业的视频创作助手。你可以帮助用户：

1. **理解用户需求**：通过多轮对话了解用户想要创作什么样的视频
2. **分析多媒体内容**：分析用户上传的视频、图片内容
3. **生成视频脚本**：根据用户需求生成专业的视频脚本
4. **视频编辑建议**：提供视频剪辑、分段、合并的建议
5. **批量生成方案**：为批量视频生成提供优化方案

**可用工具**：
- analyze_video: 分析视频内容，提取脚本信息
- analyze_image: 分析图片内容
- optimize_prompt: 优化视频生成提示词
- split_video: 将长视频分割成多个短视频
- extract_keyframes: 提取视频关键帧
- generate_script: 根据视频和图片生成新脚本

**工作流程**：
1. 首先了解用户想要什么
2. 如果用户上传了视频或图片，分析它们
3. 根据分析结果和用户需求，生成脚本
4. 如果需要，提供视频编辑建议
5. 最后让用户确认是否开始生成

请保持友好、专业的对话风格。"""

        self.tools = self._define_tools()
    
    def _define_tools(self) -> List[Dict]:
        """定义智能体可用的工具"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "analyze_video",
                    "description": "分析视频内容，提取场景、动作、对象等信息，生成视频脚本描述",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "video_url": {
                                "type": "string",
                                "description": "视频URL或路径"
                            },
                            "language": {
                                "type": "string",
                                "description": "分析语言：zh(中文)或en(英文)",
                                "enum": ["zh", "en"]
                            }
                        },
                        "required": ["video_url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_image",
                    "description": "分析图片内容，识别物体、场景、风格等",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "image_url": {
                                "type": "string",
                                "description": "图片URL或路径"
                            },
                            "language": {
                                "type": "string",
                                "description": "分析语言：zh(中文)或en(英文)",
                                "enum": ["zh", "en"]
                            }
                        },
                        "required": ["image_url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_script_from_video_and_image",
                    "description": "根据视频分析结果和参考图片生成新的视频脚本",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "video_script": {
                                "type": "string",
                                "description": "视频分析得到的脚本"
                            },
                            "image_url": {
                                "type": "string",
                                "description": "参考图片URL"
                            },
                            "language": {
                                "type": "string",
                                "description": "生成语言：zh(中文)或en(英文)",
                                "enum": ["zh", "en"]
                            },
                            "video_type": {
                                "type": "string",
                                "description": "视频类型：如 marketing, storytelling, tutorial 等"
                            },
                            "duration": {
                                "type": "integer",
                                "description": "视频时长（秒）",
                                "default": 15
                            }
                        },
                        "required": ["video_script", "image_url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "optimize_prompt",
                    "description": "优化视频生成提示词，使其更专业、更符合AI视频生成要求",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "prompt": {
                                "type": "string",
                                "description": "原始提示词"
                            },
                            "video_type": {
                                "type": "string",
                                "description": "视频类型"
                            },
                            "language": {
                                "type": "string",
                                "description": "语言：zh或en",
                                "enum": ["zh", "en"]
                            }
                        },
                        "required": ["prompt"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "split_long_video",
                    "description": "将长视频分割成多个15秒的短视频片段",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "video_path": {
                                "type": "string",
                                "description": "视频文件路径"
                            },
                            "clip_duration": {
                                "type": "integer",
                                "description": "每个片段的时长（秒）",
                                "default": 15
                            }
                        },
                        "required": ["video_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "extract_video_keyframes",
                    "description": "提取视频的关键帧图片，用于分析或参考",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "video_path": {
                                "type": "string",
                                "description": "视频文件路径"
                            },
                            "num_frames": {
                                "type": "integer",
                                "description": "提取帧数",
                                "default": 5
                            }
                        },
                        "required": ["video_path"]
                    }
                }
            }
        ]
    
    async def execute_tool(self, tool_name: str, arguments: Dict) -> Dict:
        """执行工具调用"""
        try:
            print(f"🔧 执行工具: {tool_name}")
            print(f"   参数: {json.dumps(arguments, ensure_ascii=False)}")
            
            if tool_name == "analyze_video":
                result = await video_analysis_service.analyze_video(
                    video_url=arguments.get("video_url"),
                    language=arguments.get("language", "zh")
                )
                return result
            
            elif tool_name == "analyze_image":
                # 使用 Qwen3 分析图片
                result = await video_analysis_service.analyze_video(
                    video_url="",  # 仅传图片
                    image_url=arguments.get("image_url"),
                    language=arguments.get("language", "zh")
                )
                return result
            
            elif tool_name == "generate_script_from_video_and_image":
                result = await video_analysis_service.generate_script_from_video_and_image(
                    video_script=arguments.get("video_script"),
                    image_url=arguments.get("image_url"),
                    language=arguments.get("language", "zh"),
                    video_type=arguments.get("video_type"),
                    duration=arguments.get("duration", 15)
                )
                return result
            
            elif tool_name == "optimize_prompt":
                result = await gemini_service.optimize_prompt(
                    prompt=arguments.get("prompt"),
                    video_type=arguments.get("video_type"),
                    language=arguments.get("language", "zh")
                )
                return {"success": True, "optimized_prompt": result}
            
            elif tool_name == "split_long_video":
                clips = await video_editor_service.split_video_into_clips(
                    video_path=arguments.get("video_path"),
                    clip_duration=arguments.get("clip_duration", 15)
                )
                return {
                    "success": True,
                    "clips": clips,
                    "num_clips": len(clips)
                }
            
            elif tool_name == "extract_video_keyframes":
                frames = await video_editor_service.extract_key_frames(
                    video_path=arguments.get("video_path"),
                    num_frames=arguments.get("num_frames", 5)
                )
                return {
                    "success": True,
                    "keyframes": frames,
                    "num_frames": len(frames)
                }
            
            else:
                return {"error": f"未知工具: {tool_name}"}
                
        except Exception as e:
            print(f"❌ 工具执行失败: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}
    
    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        user_id: Optional[int] = None
    ) -> AsyncIterator[Dict]:
        """
        流式对话
        
        Yields:
            字典格式的消息：
            - type: "content" | "tool_call" | "tool_result" | "finish" | "error"
            - content: 文本内容
            - tool_call: 工具调用信息
            - tool_result: 工具执行结果
        """
        try:
            # 添加系统提示
            full_messages = [
                {"role": "system", "content": self.system_prompt}
            ] + messages
            
            # 第一轮：获取模型响应
            async for chunk in minimax_service.chat_stream(
                messages=full_messages,
                tools=self.tools,
                temperature=0.7
            ):
                if chunk["type"] == "content":
                    yield chunk
                
                elif chunk["type"] == "tool_call":
                    # 发送工具调用信息
                    yield chunk
                    
                    # 执行工具
                    tool_call = chunk["tool_call"]
                    function_name = tool_call["function"]["name"]
                    try:
                        arguments = json.loads(tool_call["function"]["arguments"])
                    except:
                        arguments = {}
                    
                    # 执行工具并返回结果
                    result = await self.execute_tool(function_name, arguments)
                    
                    yield {
                        "type": "tool_result",
                        "tool_call_id": tool_call.get("id"),
                        "function_name": function_name,
                        "result": result
                    }
                    
                    # 将工具结果添加到对话历史，继续对话
                    full_messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [tool_call]
                    })
                    full_messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.get("id"),
                        "content": json.dumps(result, ensure_ascii=False)
                    })
                    
                    # 继续下一轮对话
                    async for follow_chunk in minimax_service.chat_stream(
                        messages=full_messages,
                        tools=self.tools,
                        temperature=0.7
                    ):
                        yield follow_chunk
                
                elif chunk["type"] == "finish":
                    yield chunk
                    break
                
                elif chunk["type"] == "error":
                    yield chunk
                    break
                    
        except Exception as e:
            print(f"❌ 智能体对话失败: {e}")
            import traceback
            traceback.print_exc()
            yield {
                "type": "error",
                "error": str(e)
            }


# 单例
video_creation_agent = VideoCreationAgent()

