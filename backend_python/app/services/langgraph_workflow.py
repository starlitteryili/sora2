"""
LangGraph 智能视频创作工作流
使用 LangGraph 实现完整的状态管理、条件分支、循环、并行执行等高级功能
"""
from typing import TypedDict, Annotated, Sequence, List, Dict, Any, Optional
from typing_extensions import TypedDict as ExtendedTypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
import operator
import json
import asyncio
from datetime import datetime

from .minimax_service import minimax_service
from .video_analysis_service import video_analysis_service
from .video_editor_service import video_editor_service
from .gemini_service import gemini_service


# ================================
# 状态定义
# ================================
class AgentState(TypedDict):
    """智能体状态"""
    # 消息历史（支持累加）
    messages: Annotated[Sequence[BaseMessage], operator.add]
    
    # 用户信息
    user_id: Optional[int]
    user_name: Optional[str]
    
    # 上传的媒体文件
    uploaded_video: Optional[str]
    uploaded_image: Optional[str]
    
    # 分析结果
    video_analysis: Optional[Dict]
    image_analysis: Optional[Dict]
    
    # 生成的内容
    generated_script: Optional[Dict]
    optimized_prompts: Optional[List[Dict]]
    
    # 视频编辑结果
    video_clips: Optional[List[str]]
    keyframes: Optional[List[str]]
    
    # 用户意图和需求
    user_intent: Optional[str]  # "analyze" | "generate" | "edit" | "batch"
    requirements: Optional[Dict]
    
    # 确认状态
    awaiting_confirmation: bool
    user_confirmed: Optional[bool]
    
    # 批量生成任务
    batch_tasks: Optional[List[Dict]]
    batch_results: Optional[List[Dict]]
    
    # 循环控制
    iteration_count: int
    max_iterations: int
    
    # 下一步操作
    next_action: Optional[str]
    
    # 错误信息
    errors: List[str]


# ================================
# 工具定义
# ================================
@tool
async def analyze_video_tool(video_url: str, language: str = "zh") -> Dict:
    """分析视频内容，提取场景、动作、对象等信息"""
    result = await video_analysis_service.analyze_video(
        video_url=video_url,
        language=language
    )
    return result


@tool
async def analyze_image_tool(image_url: str, language: str = "zh") -> Dict:
    """分析图片内容，识别物体、场景、风格等"""
    # 导入必要的模块
    from .gemini_service import gemini_service
    from ..utils.media_converter import convert_image_url
    
    try:
        print(f"🖼️ 开始分析图片...")
        print(f"   语言: {language}")
        print(f"   图片URL: {image_url[:100]}...")
        
        # 转换图片URL为Qwen可访问的格式
        print(f"  → 转换图片URL...")
        converted_image_url = await convert_image_url(image_url)
        print(f"  ✓ 图片URL转换完成: {converted_image_url[:100]}...")
        
        # 构建图片分析提示
        if language == 'zh':
            prompt = "请详细分析这张图片的内容，包括：场景、人物、物体、色彩、构图、风格、氛围等所有可见元素。"
        else:
            prompt = "Please analyze this image in detail, including: scene, people, objects, colors, composition, style, atmosphere, and all visible elements."
        
        # 使用gemini_service的图片分析（实际是Qwen VL）
        response = await gemini_service.client.chat.completions.create(
            model=gemini_service.model,
            messages=[{
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {'type': 'image_url', 'image_url': {'url': converted_image_url}}
                ]
            }],
            stream=False
        )
        
        analysis = response.choices[0].message.content
        print(f"✅ 图片分析完成")
        print(f"   结果长度: {len(analysis)} 字符")
        
        return {
            "success": True,
            "script": analysis,
            "summary": analysis[:500] if len(analysis) > 500 else analysis,
            "full_analysis": analysis,
            "language": language
        }
    except Exception as e:
        print(f"❌ 图片分析失败: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e)
        }


@tool
async def generate_script_tool(
    video_script: str,
    image_url: str,
    language: str = "zh",
    video_type: str = None,
    duration: int = 15
) -> Dict:
    """根据视频分析结果和参考图片生成新的视频脚本"""
    result = await video_analysis_service.generate_script_from_video_and_image(
        video_script=video_script,
        image_url=image_url,
        language=language,
        video_type=video_type,
        duration=duration
    )
    return result


@tool
async def optimize_prompt_tool(
    prompt: str,
    video_type: Optional[str] = "general",
    language: str = "zh"
) -> str:
    """优化视频生成提示词"""
    result = await gemini_service.optimize_prompt(
        prompt=prompt,
        video_type=video_type,
        language=language
    )
    return result


@tool
async def split_video_tool(video_path: str, clip_duration: int = 15) -> Dict:
    """将长视频分割成多个短视频片段"""
    clips = await video_editor_service.split_video_into_clips(
        video_path=video_path,
        clip_duration=clip_duration
    )
    return {"success": True, "clips": clips, "num_clips": len(clips)}


@tool
async def extract_keyframes_tool(video_path: str, num_frames: int = 5) -> Dict:
    """提取视频关键帧"""
    frames = await video_editor_service.extract_key_frames(
        video_path=video_path,
        num_frames=num_frames
    )
    return {"success": True, "keyframes": frames, "num_frames": len(frames)}


# 工具列表
tools = [
    analyze_video_tool,
    analyze_image_tool,
    generate_script_tool,
    optimize_prompt_tool,
    split_video_tool,
    extract_keyframes_tool
]


# ================================
# 智能体节点
# ================================
class VideoCreationWorkflow:
    """视频创作工作流"""
    
    def __init__(self):
        self.graph = self._build_graph()
        # LangGraph 使用内置状态管理，不需要额外的 memory
    
    async def node_understand_intent(self, state: AgentState) -> AgentState:
        """理解用户意图并开始需求收集"""
        await self._send_progress("understand_intent", "start", "🧠 理解用户意图...")
        print("\n🧠 节点：理解用户意图")
        
        messages = state["messages"]
        last_message = messages[-1] if messages else None
        
        if not last_message or not isinstance(last_message, HumanMessage):
            return state
        
        user_input = last_message.content.lower()
        
        # 检查是否是确认消息
        confirm_keywords = ["确认", "确定", "开始", "生成", "ok", "yes", "好的"]
        if any(kw in user_input for kw in confirm_keywords) and state.get("awaiting_confirmation"):
            state["user_confirmed"] = True
            state["user_intent"] = "confirmed"
            print("   ✅ 用户已确认")
            return state
        
        # 如果已经收集过需求，不再重复识别意图
        if state.get("requirements", {}).get("collected"):
            return state
        
        # 快速意图识别（不调用LLM）
        if "生成" in user_input or "创作" in user_input or "制作" in user_input:
            state["user_intent"] = "generate"
        elif "分析" in user_input:
            state["user_intent"] = "analyze"
        else:
            state["user_intent"] = "generate"
        
        print(f"   识别意图: {state['user_intent']}")
        
        # 初始化需求字典
        if not state.get("requirements"):
            state["requirements"] = {}
        
        return state
    
    async def node_collect_requirements(self, state: AgentState) -> AgentState:
        """收集用户需求"""
        await self._send_progress("collect_requirements", "start", "📋 收集用户需求...")
        print("\n📋 节点：收集用户需求")
        
        # 检查是否已收集
        if state.get("requirements", {}).get("collected"):
            print("   ✓ 需求已收集")
            return state
        
        requirements = state.get("requirements", {})
        messages = state["messages"]
        last_message = messages[-1] if messages else None
        
        if not last_message:
            return state
        
        user_input = last_message.content
        
        # 从用户输入中快速提取信息
        # 语言
        if not requirements.get("language"):
            if "英文" in user_input or "english" in user_input.lower():
                requirements["language"] = "en"
            elif "双语" in user_input or "中英" in user_input:
                requirements["language"] = "both"
            else:
                requirements["language"] = "zh"
        
        # 时长
        if not requirements.get("duration"):
            import re
            duration_match = re.search(r'(\d+)\s*秒', user_input)
            if duration_match:
                requirements["duration"] = int(duration_match.group(1))
        
        # 数量
        if not requirements.get("batch_count"):
            count_match = re.search(r'(\d+)\s*个', user_input)
            if count_match:
                requirements["batch_count"] = int(count_match.group(1))
            else:
                requirements["batch_count"] = 2  # 默认2个
        
        # 检查缺失项
        missing = []
        if not requirements.get("language"):
            missing.append("语言")
        if not requirements.get("duration"):
            missing.append("时长")
        if not requirements.get("video_type"):
            missing.append("使用场景")
        
        state["requirements"] = requirements
        
        # 如果有缺失项，询问用户
        if missing and not state.get("asked_requirements"):
            questions = []
            if "语言" in missing:
                questions.append("• **语言**：中文/英文/双语？")
            if "时长" in missing:
                questions.append("• **时长**：5秒/10秒/15秒？")
            if "使用场景" in missing:
                questions.append("• **场景**：产品展示/品牌宣传/创意内容/其他？")
            
            if state.get("uploaded_image") or state.get("uploaded_video"):
                questions.append(f"• **生成数量**：需要生成几个视频？（默认2个）")
            
            message = f"""好的！为了生成更符合您需求的视频，请告诉我：

{chr(10).join(questions)}

您可以直接回复，例如："中文，10秒，产品展示，生成3个"
或者回复 **跳过** 使用默认设置。"""
            
            state["messages"].append(AIMessage(content=message))
            state["asked_requirements"] = True
            await self._send_progress("collect_requirements", "waiting", "等待用户提供需求...")
            print("   📤 已询问用户需求")
        else:
            # 设置默认值
            if not requirements.get("language"):
                requirements["language"] = "zh"
            if not requirements.get("duration"):
                requirements["duration"] = 10
            if not requirements.get("video_type"):
                requirements["video_type"] = "创意内容"
            if not requirements.get("batch_count"):
                requirements["batch_count"] = 2
            
            requirements["collected"] = True
            state["requirements"] = requirements
            print("   ✅ 需求收集完成")
            print(f"   - 语言: {requirements.get('language')}")
            print(f"   - 时长: {requirements.get('duration')}秒")
            print(f"   - 场景: {requirements.get('video_type')}")
            print(f"   - 数量: {requirements.get('batch_count')}个")
        
        await self._send_progress("collect_requirements", "complete", "📋 需求收集完成")
        return state
    
    async def node_analyze_media(self, state: AgentState) -> AgentState:
        """分析媒体内容（并行执行）"""
        await self._send_progress("analyze_media", "start", "📊 分析媒体内容...")
        print("\n📊 节点：分析媒体内容")
        
        tasks = []
        
        # 获取语言设置，确保不为None
        language = state.get("requirements", {}).get("language") or "zh"
        
        # 并行分析视频和图片
        if state.get("uploaded_video"):
            print("   → 分析视频...")
            video_result = await analyze_video_tool.ainvoke({
                "video_url": state["uploaded_video"],
                "language": language
            })
            state["video_analysis"] = video_result
            print(f"   ✓ 视频分析完成")
        
        if state.get("uploaded_image"):
            print("   → 分析图片...")
            image_result = await analyze_image_tool.ainvoke({
                "image_url": state["uploaded_image"],
                "language": language
            })
            state["image_analysis"] = image_result
            print(f"   ✓ 图片分析完成")
        
        await self._send_progress("analyze_media", "complete", "✅ 媒体分析完成")
        return state
    
    async def node_generate_script(self, state: AgentState) -> AgentState:
        """生成视频脚本"""
        await self._send_progress("generate_script", "start", "✍️  生成视频脚本...")
        print("\n✍️  节点：生成视频脚本")
        
        # 获取语言设置和其他参数，确保不为None
        language = state.get("requirements", {}).get("language") or "zh"
        video_type = state.get("requirements", {}).get("video_type") or "general"
        duration = state.get("requirements", {}).get("duration")
        if duration is None or not isinstance(duration, int):
            duration = 15
        
        # 情况1: 有视频分析 + 图片 -> 生成结合脚本
        if state.get("video_analysis") and state.get("uploaded_image"):
            print("📝 根据视频脚本和图片生成新脚本...")
            video_script = state["video_analysis"].get("script", "")
            
            try:
                result = await generate_script_tool.ainvoke({
                    "video_script": video_script,
                    "image_url": state["uploaded_image"],
                    "language": language,
                    "video_type": video_type,
                    "duration": duration
                })
                state["generated_script"] = result
                print("✅ 新脚本生成完成")
            except Exception as e:
                print(f"⚠️  Qwen调用失败 ({str(e)[:80]}...)，使用备用方案")
                # 降级方案：直接结合视频分析和图片分析结果
                video_text = state["video_analysis"].get("full_analysis", "") or state["video_analysis"].get("summary", "")
                image_text = state.get("image_analysis", {}).get("full_analysis", "") or state.get("image_analysis", {}).get("summary", "")
                
                combined_chinese = f"结合视频和图片内容生成新视频：\n\n视频内容：{video_text[:500]}\n\n图片内容：{image_text[:500]}"
                combined_english = f"Generate new video combining video and image:\n\nVideo: {video_text[:500]}\n\nImage: {image_text[:500]}"
                
                state["generated_script"] = {
                    "success": True,
                    "chinese": combined_chinese,
                    "english": combined_english
                }
                print("✅ 使用备用方案生成脚本")
        
        # 情况2: 只有图片分析 -> 直接使用图片分析结果作为提示词
        elif state.get("image_analysis"):
            print("📝 基于图片分析生成视频提示词...")
            image_analysis = state["image_analysis"]
            if image_analysis.get("success"):
                script_text = image_analysis.get("full_analysis", "") or image_analysis.get("summary", "")
                print(f"   使用图片分析结果: {script_text[:100]}...")
                state["generated_script"] = {
                    "success": True,
                    "chinese": f"根据图片内容生成视频：{script_text}",
                    "english": f"Generate video based on this image: {script_text}"
                }
                print("✅ 脚本生成完成")
            else:
                print("   ⚠️  图片分析失败，无法生成脚本")
        
        # 情况3: 只有视频分析 -> 直接使用视频分析结果
        elif state.get("video_analysis"):
            print("📝 基于视频分析生成新视频提示词...")
            video_analysis = state["video_analysis"]
            if video_analysis.get("success"):
                script_text = video_analysis.get("full_analysis", "") or video_analysis.get("summary", "")
                print(f"   使用视频分析结果: {script_text[:100]}...")
                state["generated_script"] = {
                    "success": True,
                    "chinese": f"生成类似的视频：{script_text}",
                    "english": f"Generate similar video: {script_text}"
                }
                print("✅ 脚本生成完成")
            else:
                print("   ⚠️  视频分析失败，无法生成脚本")
        
        else:
            print("   ⚠️  缺少分析结果，跳过脚本生成")
        
        await self._send_progress("generate_script", "complete", "✅ 脚本生成完成" if state.get("generated_script") else "⚠️  跳过脚本生成")
        return state
    
    async def node_optimize_prompts(self, state: AgentState) -> AgentState:
        """优化提示词"""
        await self._send_progress("optimize_prompts", "start", "🎨 优化提示词...")
        print("\n🎨 节点：优化提示词")
        
        prompts_to_optimize = []
        
        # 从生成的脚本中提取提示词 (修复key名称)
        if state.get("generated_script"):
            script = state["generated_script"]
            if script.get("success"):
                chinese = script.get("chinese", "")  # 修复：chinese而不是chinese_script
                english = script.get("english", "")  # 修复：english而不是english_script
                
                print(f"   📝 提取脚本: 中文({len(chinese)}字) 英文({len(english)}字)")
                
                if chinese:
                    prompts_to_optimize.append({"text": chinese, "language": "zh"})
                if english:
                    prompts_to_optimize.append({"text": english, "language": "en"})
        
        # 优化每个提示词
        optimized = []
        video_type = state.get("requirements", {}).get("video_type") or "general"  # 确保不为None
        
        for idx, prompt_data in enumerate(prompts_to_optimize, 1):
            print(f"   → 优化提示词 {idx}/{len(prompts_to_optimize)}...")
            result = await optimize_prompt_tool.ainvoke({
                "prompt": prompt_data["text"],
                "language": prompt_data["language"],
                "video_type": video_type
            })
            
            optimized.append({
                "original": prompt_data["text"],
                "optimized": result,
                "language": prompt_data["language"]
            })
            print(f"   ✓ 提示词 {idx} 优化完成")
        
        state["optimized_prompts"] = optimized
        print(f"   ✅ 总计优化了 {len(optimized)} 个提示词")
        
        await self._send_progress("optimize_prompts", "complete", f"✅ 优化了 {len(optimized)} 个提示词")
        return state
    
    async def node_edit_video(self, state: AgentState) -> AgentState:
        """编辑视频（分割、提取关键帧等）"""
        print("\n✂️  节点：编辑视频")
        
        if not state.get("uploaded_video"):
            print("   ⚠️  没有视频需要编辑")
            return state
        
        video_path = state["uploaded_video"]
        
        # 检查是否需要分割
        requirements = state.get("requirements", {})
        if requirements.get("split_video"):
            clip_duration = requirements.get("duration", 15)
            result = await split_video_tool.ainvoke({
                "video_path": video_path,
                "clip_duration": clip_duration
            })
            state["video_clips"] = result.get("clips", [])
            print(f"   ✓ 分割为 {len(state['video_clips'])} 个片段")
        
        # 提取关键帧
        if requirements.get("extract_keyframes"):
            result = await extract_keyframes_tool.ainvoke({
                "video_path": video_path,
                "num_frames": 5
            })
            state["keyframes"] = result.get("keyframes", [])
            print(f"   ✓ 提取了 {len(state['keyframes'])} 个关键帧")
        
        return state
    
    async def node_prepare_batch(self, state: AgentState) -> AgentState:
        """准备批量任务"""
        await self._send_progress("prepare_batch", "start", "📦 准备批量任务...")
        print("\n📦 节点：准备批量任务")
        
        tasks = []
        requirements = state.get("requirements", {})
        desired_count = requirements.get("batch_count", 2)  # 从需求中获取数量
        
        print(f"   → 用户需要生成 {desired_count} 个视频")
        
        # 如果有分割的视频片段，为每个片段创建任务
        if state.get("video_clips"):
            print(f"   → 基于 {len(state['video_clips'])} 个视频片段创建任务...")
            for idx, clip in enumerate(state["video_clips"]):
                task = {
                    "id": idx + 1,
                    "type": "video_clip",
                    "source": clip,
                    "prompt": state.get("optimized_prompts", [{}])[0].get("optimized", ""),
                    "status": "pending"
                }
                tasks.append(task)
        
        # 如果有优化的提示词，根据需求数量创建任务
        elif state.get("optimized_prompts"):
            prompts = state.get("optimized_prompts", [])
            print(f"   → 有 {len(prompts)} 个优化提示词，需要生成 {desired_count} 个视频")
            
            # 如果提示词数量少于需求数量，重复使用提示词
            for idx in range(desired_count):
                prompt_data = prompts[idx % len(prompts)]  # 循环使用提示词
                prompt_text = prompt_data.get("optimized", "")
                print(f"   → 任务 {idx + 1}: {prompt_text[:100]}...")
                task = {
                    "id": idx + 1,
                    "type": "generated",
                    "prompt": prompt_text,
                    "language": prompt_data.get("language", "zh"),
                    "status": "pending"
                }
                tasks.append(task)
        
        # 如果有生成的脚本但没有优化提示词，直接使用脚本创建任务
        elif state.get("generated_script"):
            script = state["generated_script"]
            if script.get("success"):
                print(f"   → 基于生成的脚本创建任务...")
                # 使用中文和英文脚本创建2个任务
                chinese = script.get("chinese", "")
                english = script.get("english", "")
                
                if chinese:
                    print(f"   → 任务 1 (中文): {chinese[:80]}...")
                    tasks.append({
                        "id": 1,
                        "type": "generated",
                        "prompt": chinese,
                        "language": "zh",
                        "status": "pending"
                    })
                
                if english and english != chinese:  # 避免重复
                    print(f"   → 任务 2 (英文): {english[:80]}...")
                    tasks.append({
                        "id": len(tasks) + 1,
                        "type": "generated",
                        "prompt": english,
                        "language": "en",
                        "status": "pending"
                    })
            else:
                print(f"   ⚠️  脚本生成失败，无法创建任务")
        
        else:
            print(f"   ⚠️  没有视频片段、优化提示词或生成的脚本，无法创建任务")
            print(f"   调试信息:")
            print(f"   - video_clips: {bool(state.get('video_clips'))}")
            print(f"   - optimized_prompts: {bool(state.get('optimized_prompts'))}")
            print(f"   - generated_script: {bool(state.get('generated_script'))}")
        
        state["batch_tasks"] = tasks
        print(f"   ✅ 总计准备了 {len(tasks)} 个批量任务")
        
        await self._send_progress("prepare_batch", "complete", f"✅ 准备了 {len(tasks)} 个批量任务", {"task_count": len(tasks)})
        return state
    
    async def node_request_confirmation(self, state: AgentState) -> AgentState:
        """请求用户确认"""
        print("\n✋ 节点：请求用户确认")
        
        # 生成确认消息
        confirmation_msg = self._generate_confirmation_message(state)
        
        state["messages"].append(AIMessage(content=confirmation_msg))
        state["awaiting_confirmation"] = True
        
        print("   📤 发送确认请求给用户")
        
        return state
    
    async def node_execute_generation(self, state: AgentState) -> AgentState:
        """执行视频生成"""
        await self._send_progress("execute_generation", "start", "🎬 执行视频生成...")
        print("\n🎬 节点：执行视频生成")
        
        if not state.get("user_confirmed"):
            print("   ⚠️  用户未确认，跳过生成")
            return state
        
        batch_tasks = state.get("batch_tasks", [])
        
        if not batch_tasks:
            print("   ⚠️  没有批量任务需要执行")
            print("   💡 提示：请确保已生成脚本并优化提示词")
            return state
        
        print(f"   → 准备提交 {len(batch_tasks)} 个生成任务到Sora2 API...")
        
        # 导入Sora服务
        from .sora_service import sora_service
        
        # 调用实际的Sora视频生成API
        batch_results = []
        success_count = 0
        failed_count = 0
        
        for idx, task in enumerate(batch_tasks, 1):
            prompt = task.get('prompt', '')
            print(f"\n   📤 提交任务 {idx}/{len(batch_tasks)}")
            print(f"      提示词: {prompt[:80]}...")
            
            try:
                # 提交到Sora2 API
                sora_result = await sora_service.submit_video_task(
                    prompt=prompt,
                    image_url=task.get('image_url'),  # 如果有参考图片
                    aspect_ratio=task.get('aspect_ratio', '9:16'),
                    duration=task.get('duration', 10),
                    size=task.get('size', 'small')
                )
                
                if sora_result.get('success'):
                    success_count += 1
                    result = {
                        "task_id": sora_result.get('task_id'),
                        "local_id": task["id"],
                        "status": "pending",
                        "prompt": prompt,
                        "language": task.get("language", "zh"),
                        "message": "任务已提交到Sora2队列，正在生成中..."
                    }
                    print(f"      ✅ 成功 - Sora任务ID: {sora_result.get('task_id')}")
                else:
                    failed_count += 1
                    result = {
                        "task_id": None,
                        "local_id": task["id"],
                        "status": "failed",
                        "prompt": prompt,
                        "language": task.get("language", "zh"),
                        "error": sora_result.get('error', '未知错误'),
                        "message": f"提交失败: {sora_result.get('error', '未知错误')}"
                    }
                    print(f"      ❌ 失败 - {sora_result.get('error')}")
                
                batch_results.append(result)
                
            except Exception as e:
                failed_count += 1
                print(f"      ❌ 异常 - {str(e)}")
                result = {
                    "task_id": None,
                    "local_id": task["id"],
                    "status": "failed",
                    "prompt": prompt,
                    "language": task.get("language", "zh"),
                    "error": str(e),
                    "message": f"提交异常: {str(e)}"
                }
                batch_results.append(result)
            
            # 避免请求过快，稍微延迟
            if idx < len(batch_tasks):
                await asyncio.sleep(0.5)
        
        state["batch_results"] = batch_results
        print(f"\n   📊 提交完成统计:")
        print(f"      ✅ 成功: {success_count} 个")
        print(f"      ❌ 失败: {failed_count} 个")
        print(f"      📝 总计: {len(batch_results)} 个")
        print(f"   💡 任务将在后台处理，请在'我的视频'页面查看进度")
        
        return state
    
    async def node_chat_response(self, state: AgentState) -> AgentState:
        """普通对话响应"""
        print("\n💬 节点：对话响应")
        
        messages = state["messages"]
        
        # 使用 MiniMax2 生成回复
        response = await minimax_service.chat(
            messages=[{"role": msg.type, "content": msg.content} for msg in messages[-5:]],
            temperature=0.7
        )
        
        content = response.get("content", "抱歉，我现在无法回复。")
        state["messages"].append(AIMessage(content=content))
        
        print(f"   📤 回复: {content[:50]}...")
        
        return state
    
    def _generate_confirmation_message(self, state: AgentState) -> str:
        """生成确认消息"""
        requirements = state.get("requirements", {})
        batch_tasks = state.get("batch_tasks", [])
        
        msg = "✅ **准备就绪！**\n\n"
        msg += "📋 **您的需求**：\n"
        
        if requirements.get("language"):
            msg += f"• 语言: {requirements['language']}\n"
        if requirements.get("duration"):
            msg += f"• 时长: {requirements['duration']}秒\n"
        if requirements.get("video_type"):
            msg += f"• 场景: {requirements['video_type']}\n"
        if requirements.get("batch_count"):
            msg += f"• 数量: {requirements['batch_count']}个视频\n"
        
        msg += "\n📊 **处理进度**：\n"
        
        if state.get("video_analysis"):
            msg += "✅ 视频分析完成\n"
        
        if state.get("image_analysis"):
            msg += "✅ 图片分析完成\n"
        
        if state.get("generated_script"):
            msg += "✅ 脚本生成完成\n"
        
        if state.get("optimized_prompts"):
            msg += f"✅ 提示词优化完成 ({len(state['optimized_prompts'])}个)\n"
        
        if batch_tasks:
            msg += f"\n🎬 **生成任务**：{len(batch_tasks)}个视频\n"
            
            # 预计时间
            duration = requirements.get("duration", 10)
            estimated_time = len(batch_tasks) * duration * 20  # 每秒视频约20秒生成时间
            estimated_minutes = estimated_time // 60
            
            msg += f"⏱️ **预计时间**：约 {estimated_minutes} 分钟\n"
            
            # 显示前2个提示词预览
            msg += "\n📝 **提示词预览**：\n"
            for i, task in enumerate(batch_tasks[:2], 1):
                prompt = task.get("prompt", "")
                msg += f"{i}. {prompt[:60]}...\n"
            
            if len(batch_tasks) > 2:
                msg += f"... 还有 {len(batch_tasks) - 2} 个任务\n"
        
        msg += "\n✅ 确认开始生成请回复 **确认**\n"
        msg += "🔄 需要修改请回复 **修改** 或直接告诉我要改什么"
        
        return msg
    
    # ================================
    # 条件分支函数
    # ================================
    def should_collect_requirements(self, state: AgentState) -> str:
        """判断是否需要收集需求"""
        # 如果是确认消息，跳过需求收集
        if state.get("user_intent") == "confirmed":
            return "skip_collect"
        
        # 如果需求已收集，跳过
        if state.get("requirements", {}).get("collected"):
            return "skip_collect"
        
        # 如果已经询问过用户，等待用户回复
        if state.get("asked_requirements"):
            return "need_more"
        
        # 需要收集需求
        return "collect"
    
    def should_analyze_media(self, state: AgentState) -> str:
        """判断是否需要分析媒体"""
        # 如果需求未收集完，不分析
        if not state.get("requirements", {}).get("collected"):
            return "skip_analyze"
        
        if state.get("uploaded_video") or state.get("uploaded_image"):
            return "analyze"
        return "skip_analyze"
    
    def should_edit_video(self, state: AgentState) -> str:
        """判断是否需要编辑视频"""
        intent = state.get("user_intent", "")
        if intent in ["edit", "batch"] and state.get("uploaded_video"):
            return "edit"
        return "skip_edit"
    
    def should_generate_script(self, state: AgentState) -> str:
        """判断是否需要生成脚本"""
        intent = state.get("user_intent", "")
        if intent in ["generate", "batch"] and (state.get("video_analysis") or state.get("image_analysis")):
            return "generate"
        return "skip_generate"
    
    def should_prepare_batch(self, state: AgentState) -> str:
        """判断是否需要准备批量任务"""
        intent = state.get("user_intent", "")
        if intent == "batch":
            return "batch"
        return "single"
    
    def check_confirmation(self, state: AgentState) -> str:
        """检查用户确认状态"""
        if state.get("awaiting_confirmation"):
            if state.get("user_confirmed"):
                return "confirmed"
            else:
                return "waiting"
        return "no_confirmation_needed"
    
    def should_continue_iteration(self, state: AgentState) -> str:
        """判断是否继续迭代"""
        iteration = state.get("iteration_count", 0)
        max_iter = state.get("max_iterations", 5)
        
        if iteration < max_iter and state.get("next_action"):
            return "continue"
        return "end"
    
    # ================================
    # 构建图
    # ================================
    def _build_graph(self):
        """构建 LangGraph 工作流图"""
        workflow = StateGraph(AgentState)
        
        # 添加节点
        workflow.add_node("understand_intent", self.node_understand_intent)
        workflow.add_node("collect_requirements", self.node_collect_requirements)
        workflow.add_node("analyze_media", self.node_analyze_media)
        workflow.add_node("generate_script", self.node_generate_script)
        workflow.add_node("optimize_prompts", self.node_optimize_prompts)
        workflow.add_node("edit_video", self.node_edit_video)
        workflow.add_node("prepare_batch", self.node_prepare_batch)
        workflow.add_node("request_confirmation", self.node_request_confirmation)
        workflow.add_node("execute_generation", self.node_execute_generation)
        workflow.add_node("chat_response", self.node_chat_response)
        
        # 设置入口
        workflow.set_entry_point("understand_intent")
        
        # 添加条件边 - 先收集需求
        workflow.add_conditional_edges(
            "understand_intent",
            self.should_collect_requirements,
            {
                "collect": "collect_requirements",
                "need_more": END,  # 等待用户回复
                "skip_collect": "analyze_media"  # 如果是确认消息，直接跳到分析
            }
        )
        
        # 需求收集后判断是否继续
        workflow.add_conditional_edges(
            "collect_requirements",
            lambda s: "continue" if s.get("requirements", {}).get("collected") else "wait",
            {
                "continue": "analyze_media",
                "wait": END  # 等待用户回复
            }
        )
        
        # 分析媒体后进入生成脚本
        workflow.add_edge("analyze_media", "generate_script")
        
        workflow.add_conditional_edges(
            "edit_video",
            self.should_generate_script,
            {
                "generate": "generate_script",
                "skip_generate": "prepare_batch"
            }
        )
        
        workflow.add_conditional_edges(
            "generate_script",
            self.should_prepare_batch,
            {
                "batch": "optimize_prompts",
                "single": "optimize_prompts"
            }
        )
        
        workflow.add_edge("optimize_prompts", "prepare_batch")
        workflow.add_edge("prepare_batch", "request_confirmation")
        
        workflow.add_conditional_edges(
            "request_confirmation",
            self.check_confirmation,
            {
                "confirmed": "execute_generation",
                "waiting": END,
                "no_confirmation_needed": "chat_response"
            }
        )
        
        workflow.add_edge("execute_generation", END)
        workflow.add_edge("chat_response", END)
        
        return workflow.compile()
    
    async def run(self, user_message: str, state: Dict = None, progress_callback=None) -> AgentState:
        """运行工作流"""
        # 存储进度回调
        self.progress_callback = progress_callback
        
        # 初始化状态
        if state is None:
            state = {
                "messages": [HumanMessage(content=user_message)],
                "iteration_count": 0,
                "max_iterations": 5,
                "awaiting_confirmation": False,
                "errors": []
            }
        else:
            state["messages"].append(HumanMessage(content=user_message))
        
        # 执行图
        result = await self.graph.ainvoke(state)
        
        return result
    
    async def _send_progress(self, node_name: str, status: str, message: str, data: dict = None):
        """发送进度信息"""
        if self.progress_callback:
            progress_data = {
                "node": node_name,
                "status": status,  # "start", "progress", "complete", "error"
                "message": message
            }
            if data:
                progress_data.update(data)
            await self.progress_callback(progress_data)


# 单例
video_creation_workflow = VideoCreationWorkflow()

