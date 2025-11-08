"""
增强版智能视频创作工作流
支持多轮对话、详细需求收集、生成模式选择、会话管理等
"""
from typing import TypedDict, Annotated, Sequence, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
import operator
import json
import asyncio
from datetime import datetime, timedelta
import uuid

from .minimax_service import minimax_service
from .video_analysis_service import video_analysis_service
from .gemini_service import gemini_service


# ================================
# 增强状态定义
# ================================
class EnhancedAgentState(TypedDict):
    """增强的智能体状态"""
    # 基础信息
    messages: Annotated[Sequence[BaseMessage], operator.add]
    user_id: Optional[int]
    session_id: str  # 会话ID
    
    # 上传的媒体
    uploaded_video: Optional[str]
    uploaded_image: Optional[str]
    reference_videos: Optional[List[str]]  # 多个参考视频
    reference_images: Optional[List[str]]  # 多个参考图片
    
    # 需求收集阶段
    requirements_collected: bool  # 是否已收集需求
    requirements: Dict  # 用户需求详情
    missing_requirements: List[str]  # 缺失的需求项
    
    # 分析结果
    video_analysis: Optional[Dict]
    image_analysis: Optional[Dict]
    
    # 生成配置
    generation_config: Optional[Dict]  # 生成配置
    generation_mode: Optional[str]  # "1:1" | "1:n" | "n:n"
    batch_count: int  # 批量数量
    
    # 提示词和脚本
    generated_scripts: Optional[List[Dict]]  # 多个脚本
    optimized_prompts: Optional[List[Dict]]  # 优化后的提示词
    
    # 确认阶段
    stage: str  # "collect" | "confirm_requirements" | "confirm_prompts" | "generating" | "completed"
    awaiting_user_input: bool
    preview_data: Optional[Dict]  # 预览数据
    
    # 生成结果
    generation_results: Optional[List[Dict]]  # 生成结果列表
    estimated_time: Optional[int]  # 预计生成时间（秒）
    
    # 用户操作
    user_action: Optional[str]  # "confirm" | "regenerate" | "modify" | "download" | "publish"
    
    # 错误和循环控制
    errors: List[str]
    iteration_count: int
    max_iterations: int


# ================================
# 需求模板定义
# ================================
REQUIREMENT_TEMPLATE = {
    "language": {
        "label": "语言",
        "options": ["中文", "英文", "中英双语"],
        "required": True,
        "question": "您希望生成的视频使用什么语言？"
    },
    "video_type": {
        "label": "视频类型",
        "options": ["产品展示", "品牌宣传", "教育培训", "娱乐内容", "新闻资讯", "创意短片", "其他"],
        "required": True,
        "question": "这个视频主要用于什么场景？"
    },
    "duration": {
        "label": "时长",
        "options": ["5秒", "10秒", "15秒", "30秒", "60秒", "自定义"],
        "required": True,
        "question": "您希望视频时长是多少？"
    },
    "aspect_ratio": {
        "label": "比例",
        "options": ["9:16 (竖屏)", "16:9 (横屏)", "1:1 (方形)", "4:3", "21:9"],
        "required": True,
        "question": "视频的宽高比是？"
    },
    "style": {
        "label": "风格",
        "options": ["写实", "卡通", "科幻", "复古", "简约", "奢华", "自然", "未来感", "其他"],
        "required": False,
        "question": "您偏好什么风格？"
    },
    "key_points": {
        "label": "关键要点",
        "type": "text",
        "required": False,
        "question": "有哪些必须包含的关键元素或信息？"
    },
    "generation_mode": {
        "label": "生成模式",
        "options": [
            "单个视频 (1:1)",
            "单个创意多个变体 (1:n)",
            "多个创意多个视频 (n:n)"
        ],
        "required": True,
        "question": "您需要生成多少个视频？"
    },
    "batch_count": {
        "label": "生成数量",
        "type": "number",
        "required": False,
        "question": "需要生成几个视频？（如果是批量模式）"
    }
}


# ================================
# 工作流类
# ================================
class EnhancedVideoCreationWorkflow:
    """增强版视频创作工作流"""
    
    def __init__(self):
        self.graph = self._build_graph()
        self.progress_callback = None
    
    async def node_collect_requirements(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """收集用户需求"""
        await self._send_progress("collect_requirements", "start", "📋 收集用户需求...")
        print("\n📋 节点：收集用户需求")
        
        # 检查是否已收集需求
        if state.get("requirements_collected"):
            print("   ✓ 需求已收集")
            return state
        
        # 分析用户消息，提取已有信息
        messages = state["messages"]
        last_message = messages[-1] if messages else None
        
        if not last_message:
            return state
        
        user_input = last_message.content
        
        # 使用LLM分析用户输入，提取需求信息
        system_prompt = f"""你是一个需求分析专家。分析用户的输入，提取视频生成需求信息。

需求模板：
{json.dumps(REQUIREMENT_TEMPLATE, ensure_ascii=False, indent=2)}

用户输入："{user_input}"

请分析并提取已知的需求信息，以及哪些信息还缺失。

返回JSON格式：
{{
  "extracted_requirements": {{
    "language": "值或null",
    "video_type": "值或null",
    ...
  }},
  "missing_requirements": ["缺失的字段1", "缺失的字段2"],
  "confidence": 0.0-1.0
}}"""
        
        try:
            response = await minimax_service.chat(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                temperature=0.3
            )
            
            content = response.get("content", "")
            if "{" in content and "}" in content:
                json_str = content[content.find("{"):content.rfind("}")+1]
                analysis = json.loads(json_str)
                
                extracted = analysis.get("extracted_requirements", {})
                missing = analysis.get("missing_requirements", [])
                
                # 更新状态
                state["requirements"] = extracted
                state["missing_requirements"] = missing
                
                print(f"   ✓ 已提取需求: {len([v for v in extracted.values() if v])} 项")
                print(f"   ⚠️  缺失需求: {len(missing)} 项")
                
                # 如果还有缺失项，生成询问消息
                if missing:
                    questions = []
                    for field in missing[:3]:  # 一次最多问3个问题
                        if field in REQUIREMENT_TEMPLATE:
                            template = REQUIREMENT_TEMPLATE[field]
                            question = template["question"]
                            if "options" in template:
                                question += f"\n选项: {', '.join(template['options'])}"
                            questions.append(f"• {question}")
                    
                    message = "为了更好地生成视频，我需要了解以下信息：\n\n" + "\n".join(questions)
                    state["messages"].append(AIMessage(content=message))
                    state["awaiting_user_input"] = True
                    state["stage"] = "collect"
                else:
                    state["requirements_collected"] = True
                    state["awaiting_user_input"] = False
                    print("   ✅ 需求收集完成")
        
        except Exception as e:
            print(f"   ❌ 需求分析失败: {e}")
            # 降级方案：询问基础问题
            message = """为了更好地为您生成视频，请告诉我：

1. 视频语言：中文 / 英文 / 双语
2. 使用场景：产品展示 / 品牌宣传 / 教育培训 / 其他
3. 视频时长：5秒 / 10秒 / 15秒 / 30秒
4. 生成数量：单个视频 / 批量生成（几个？）

您可以直接回复，例如："中文，产品展示，10秒，生成3个视频" """
            
            state["messages"].append(AIMessage(content=message))
            state["awaiting_user_input"] = True
            state["stage"] = "collect"
        
        await self._send_progress("collect_requirements", "complete", "📋 需求收集阶段完成")
        return state
    
    async def node_confirm_requirements(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """确认用户需求"""
        await self._send_progress("confirm_requirements", "start", "✅ 确认需求...")
        print("\n✅ 节点：确认需求")
        
        requirements = state.get("requirements", {})
        
        # 生成需求确认消息
        confirmation_parts = ["请确认以下需求是否正确：\n"]
        
        for key, value in requirements.items():
            if value and key in REQUIREMENT_TEMPLATE:
                label = REQUIREMENT_TEMPLATE[key]["label"]
                confirmation_parts.append(f"• **{label}**: {value}")
        
        # 添加参考资料信息
        if state.get("uploaded_video"):
            confirmation_parts.append(f"• **参考视频**: 已上传")
        if state.get("uploaded_image"):
            confirmation_parts.append(f"• **参考图片**: 已上传")
        
        confirmation_parts.append("\n如果需要修改，请直接告诉我。如果确认无误，请回复 **确认** 或 **开始生成**。")
        
        message = "\n".join(confirmation_parts)
        state["messages"].append(AIMessage(content=message))
        state["awaiting_user_input"] = True
        state["stage"] = "confirm_requirements"
        
        # 生成预览数据
        state["preview_data"] = {
            "requirements": requirements,
            "has_video": bool(state.get("uploaded_video")),
            "has_image": bool(state.get("uploaded_image"))
        }
        
        await self._send_progress("confirm_requirements", "complete", "✅ 等待用户确认需求")
        return state
    
    async def node_analyze_references(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """分析参考资料"""
        await self._send_progress("analyze_references", "start", "📊 分析参考资料...")
        print("\n📊 节点：分析参考资料")
        
        language = state.get("requirements", {}).get("language", "中文")
        lang_code = "zh" if "中" in language else "en"
        
        # 分析视频
        if state.get("uploaded_video") and not state.get("video_analysis"):
            print("   → 分析视频...")
            from .langgraph_workflow import analyze_video_tool
            video_result = await analyze_video_tool.ainvoke({
                "video_url": state["uploaded_video"],
                "language": lang_code
            })
            state["video_analysis"] = video_result
            print(f"   ✓ 视频分析完成")
        
        # 分析图片
        if state.get("uploaded_image") and not state.get("image_analysis"):
            print("   → 分析图片...")
            from .langgraph_workflow import analyze_image_tool
            image_result = await analyze_image_tool.ainvoke({
                "image_url": state["uploaded_image"],
                "language": lang_code
            })
            state["image_analysis"] = image_result
            print(f"   ✓ 图片分析完成")
        
        await self._send_progress("analyze_references", "complete", "📊 参考资料分析完成")
        return state
    
    async def node_generate_scripts(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """生成视频脚本"""
        await self._send_progress("generate_scripts", "start", "✍️ 生成视频脚本...")
        print("\n✍️ 节点：生成视频脚本")
        
        requirements = state.get("requirements", {})
        generation_mode = requirements.get("generation_mode", "单个视频 (1:1)")
        batch_count = state.get("batch_count", 1)
        
        # 根据生成模式确定脚本数量
        if "1:1" in generation_mode:
            script_count = 1
        elif "1:n" in generation_mode:
            script_count = 1  # 一个脚本，多个变体
        elif "n:n" in generation_mode:
            script_count = batch_count  # 多个脚本
        else:
            script_count = 1
        
        print(f"   → 生成 {script_count} 个脚本...")
        
        # 这里简化处理，实际应该调用脚本生成服务
        scripts = []
        for i in range(script_count):
            script = {
                "id": i + 1,
                "chinese": f"脚本 {i+1} - 中文版本",
                "english": f"Script {i+1} - English version"
            }
            scripts.append(script)
        
        state["generated_scripts"] = scripts
        print(f"   ✅ 生成了 {len(scripts)} 个脚本")
        
        await self._send_progress("generate_scripts", "complete", f"✍️ 生成了 {len(scripts)} 个脚本")
        return state
    
    async def node_optimize_prompts(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """优化提示词"""
        await self._send_progress("optimize_prompts", "start", "🎨 优化提示词...")
        print("\n🎨 节点：优化提示词")
        
        scripts = state.get("generated_scripts", [])
        requirements = state.get("requirements", {})
        generation_mode = requirements.get("generation_mode", "单个视频 (1:1)")
        batch_count = state.get("batch_count", 1)
        
        # 根据生成模式确定提示词数量
        if "1:1" in generation_mode:
            prompt_count = 1
        elif "1:n" in generation_mode:
            prompt_count = batch_count  # 一个脚本，多个提示词变体
        elif "n:n" in generation_mode:
            prompt_count = len(scripts) * max(1, batch_count // len(scripts))
        else:
            prompt_count = len(scripts)
        
        print(f"   → 优化 {prompt_count} 个提示词...")
        
        optimized = []
        # 简化处理
        for i in range(prompt_count):
            optimized.append({
                "id": i + 1,
                "prompt": f"Optimized prompt {i+1}",
                "language": "zh"
            })
        
        state["optimized_prompts"] = optimized
        print(f"   ✅ 优化了 {len(optimized)} 个提示词")
        
        await self._send_progress("optimize_prompts", "complete", f"🎨 优化了 {len(optimized)} 个提示词")
        return state
    
    async def node_preview_prompts(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """预览提示词并请求确认"""
        await self._send_progress("preview_prompts", "start", "👁️ 生成提示词预览...")
        print("\n👁️ 节点：预览提示词")
        
        prompts = state.get("optimized_prompts", [])
        requirements = state.get("requirements", {})
        
        # 计算预计生成时间
        duration_str = requirements.get("duration", "10秒")
        duration_seconds = int(''.join(filter(str.isdigit, duration_str)) or 10)
        
        # 假设每个视频生成时间 = 时长 × 30秒
        estimated_time = len(prompts) * duration_seconds * 30
        state["estimated_time"] = estimated_time
        
        # 生成预览消息
        preview_parts = [
            "🎬 **视频生成预览**\n",
            f"📊 **生成配置**：",
            f"• 数量: {len(prompts)} 个视频",
            f"• 时长: {duration_str}",
            f"• 比例: {requirements.get('aspect_ratio', '9:16')}",
            f"• 语言: {requirements.get('language', '中文')}",
            f"\n⏱️ **预计生成时间**: 约 {estimated_time // 60} 分钟\n",
            f"📝 **提示词预览**："
        ]
        
        for i, prompt in enumerate(prompts[:3], 1):  # 最多显示3个
            preview_parts.append(f"{i}. {prompt['prompt'][:80]}...")
        
        if len(prompts) > 3:
            preview_parts.append(f"... 还有 {len(prompts) - 3} 个提示词")
        
        preview_parts.append("\n✅ 确认开始生成请回复 **确认**")
        preview_parts.append("🔄 需要修改请回复 **修改**")
        
        message = "\n".join(preview_parts)
        state["messages"].append(AIMessage(content=message))
        state["awaiting_user_input"] = True
        state["stage"] = "confirm_prompts"
        
        # 保存预览数据
        state["preview_data"] = {
            "prompts": prompts,
            "estimated_time": estimated_time,
            "requirements": requirements
        }
        
        await self._send_progress("preview_prompts", "complete", "👁️ 等待用户确认提示词")
        return state
    
    async def node_execute_generation(self, state: EnhancedAgentState) -> EnhancedAgentState:
        """执行视频生成"""
        await self._send_progress("execute_generation", "start", "🎬 执行视频生成...")
        print("\n🎬 节点：执行视频生成")
        
        prompts = state.get("optimized_prompts", [])
        print(f"   → 提交 {len(prompts)} 个生成任务...")
        
        # 调用实际的Sora服务
        from .sora_service import sora_service
        
        results = []
        for i, prompt_data in enumerate(prompts, 1):
            print(f"   📤 提交任务 {i}/{len(prompts)}")
            
            try:
                result = await sora_service.submit_video_task(
                    prompt=prompt_data["prompt"],
                    duration=10,
                    aspect_ratio="9:16"
                )
                
                results.append({
                    "id": i,
                    "task_id": result.get("task_id"),
                    "status": "pending",
                    "prompt": prompt_data["prompt"]
                })
                print(f"      ✅ 成功")
            except Exception as e:
                print(f"      ❌ 失败: {e}")
                results.append({
                    "id": i,
                    "status": "failed",
                    "error": str(e)
                })
        
        state["generation_results"] = results
        state["stage"] = "completed"
        
        # 生成完成消息
        success_count = len([r for r in results if r.get("status") != "failed"])
        message = f"""✅ **生成任务已提交**

📊 **统计**：
• 成功: {success_count} 个
• 失败: {len(results) - success_count} 个

💡 视频正在后台生成中，您可以：
• 前往「我的视频」页面查看进度
• 继续与我对话创建新视频
• 回复 **新建会话** 开始新的创作"""
        
        state["messages"].append(AIMessage(content=message))
        
        await self._send_progress("execute_generation", "complete", f"🎬 已提交 {len(results)} 个生成任务")
        return state
    
    # ================================
    # 条件分支函数
    # ================================
    def should_collect_more(self, state: EnhancedAgentState) -> str:
        """判断是否需要继续收集需求"""
        if state.get("requirements_collected"):
            return "collected"
        return "need_more"
    
    def check_user_confirmation(self, state: EnhancedAgentState) -> str:
        """检查用户确认状态"""
        stage = state.get("stage", "collect")
        
        # 检查最后一条用户消息
        messages = state.get("messages", [])
        last_user_msg = None
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                last_user_msg = msg.content.lower()
                break
        
        if not last_user_msg:
            return "waiting"
        
        # 确认关键词
        confirm_keywords = ["确认", "确定", "开始", "生成", "ok", "yes"]
        if any(kw in last_user_msg for kw in confirm_keywords):
            return "confirmed"
        
        # 修改关键词
        modify_keywords = ["修改", "更改", "不对", "重新"]
        if any(kw in last_user_msg for kw in modify_keywords):
            return "modify"
        
        return "waiting"
    
    # ================================
    # 构建图
    # ================================
    def _build_graph(self):
        """构建增强版工作流图"""
        workflow = StateGraph(EnhancedAgentState)
        
        # 添加节点
        workflow.add_node("collect_requirements", self.node_collect_requirements)
        workflow.add_node("confirm_requirements", self.node_confirm_requirements)
        workflow.add_node("analyze_references", self.node_analyze_references)
        workflow.add_node("generate_scripts", self.node_generate_scripts)
        workflow.add_node("optimize_prompts", self.node_optimize_prompts)
        workflow.add_node("preview_prompts", self.node_preview_prompts)
        workflow.add_node("execute_generation", self.node_execute_generation)
        
        # 设置入口
        workflow.set_entry_point("collect_requirements")
        
        # 添加条件边
        workflow.add_conditional_edges(
            "collect_requirements",
            self.should_collect_more,
            {
                "collected": "confirm_requirements",
                "need_more": END
            }
        )
        
        workflow.add_edge("confirm_requirements", END)  # 等待用户确认
        
        # 用户确认后，继续流程
        workflow.add_edge("analyze_references", "generate_scripts")
        workflow.add_edge("generate_scripts", "optimize_prompts")
        workflow.add_edge("optimize_prompts", "preview_prompts")
        workflow.add_edge("preview_prompts", END)  # 等待用户确认
        workflow.add_edge("execute_generation", END)
        
        return workflow.compile()
    
    async def run(self, user_message: str, state: Dict = None, progress_callback=None) -> EnhancedAgentState:
        """运行工作流"""
        self.progress_callback = progress_callback
        
        # 初始化状态
        if state is None:
            state = {
                "messages": [HumanMessage(content=user_message)],
                "session_id": str(uuid.uuid4()),
                "requirements_collected": False,
                "requirements": {},
                "missing_requirements": [],
                "stage": "collect",
                "awaiting_user_input": False,
                "batch_count": 1,
                "errors": [],
                "iteration_count": 0,
                "max_iterations": 10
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
                "status": status,
                "message": message
            }
            if data:
                progress_data.update(data)
            await self.progress_callback(progress_data)


# 单例
enhanced_workflow = EnhancedVideoCreationWorkflow()



