"""
智能体对话路由 - 使用 LangGraph 工作流
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import List, Dict, Optional
from pydantic import BaseModel
import json
from ..services.langgraph_workflow import video_creation_workflow
from langchain_core.messages import HumanMessage, AIMessage
from ..middlewares.auth import require_auth

router = APIRouter(prefix="/api/agent", tags=["Agent"])


class ChatMessage(BaseModel):
    role: str  # "user" | "assistant" | "system"
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


@router.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket 智能体聊天端点 - 使用 LangGraph 工作流
    
    支持：
    - 实时对话
    - 多模态分析（视频/图片）
    - 自动剪辑
    - 批量生成
    - 状态管理和记忆
    """
    await websocket.accept()
    
    print("✅ WebSocket 连接已建立")
    
    # 会话状态（保持整个会话的状态）
    session_state = None
    
    # 定义进度回调函数
    async def send_progress(progress_data: dict):
        """发送工作流进度到前端"""
        try:
            await websocket.send_text(json.dumps({
                "type": "workflow_progress",
                **progress_data
            }, ensure_ascii=False))
        except Exception as e:
            print(f"⚠️ 发送进度失败: {e}")
    
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            print(f"📥 收到消息: {message_data}")
            
            user_message = message_data.get("message", "")
            uploaded_video = message_data.get("uploaded_video")
            uploaded_image = message_data.get("uploaded_image")
            user_confirmed = message_data.get("user_confirmed")
            
            # 构建或更新状态
            if session_state is None:
                session_state = {
                    "messages": [],
                    "user_id": message_data.get("user_id"),
                    "uploaded_video": uploaded_video,
                    "uploaded_image": uploaded_image,
                    "iteration_count": 0,
                    "max_iterations": 5,
                    "awaiting_confirmation": False,
                    "user_confirmed": user_confirmed,
                    "errors": []
                }
            else:
                # 更新状态
                if uploaded_video:
                    session_state["uploaded_video"] = uploaded_video
                if uploaded_image:
                    session_state["uploaded_image"] = uploaded_image
                if user_confirmed is not None:
                    session_state["user_confirmed"] = user_confirmed
                    session_state["awaiting_confirmation"] = False
            
            # 发送处理中消息
            await websocket.send_text(json.dumps({
                "type": "status",
                "status": "processing",
                "message": "正在处理您的请求..."
            }, ensure_ascii=False))
            
            # 执行工作流
            try:
                result_state = await video_creation_workflow.run(
                    user_message=user_message,
                    state=session_state,
                    progress_callback=send_progress
                )
                
                # 更新会话状态
                session_state = result_state
                
                # 发送最后的AI消息
                messages = result_state.get("messages", [])
                if messages:
                    last_msg = messages[-1]
                    if isinstance(last_msg, AIMessage):
                        await websocket.send_text(json.dumps({
                            "type": "message",
                            "role": "assistant",
                            "content": last_msg.content,
                            "state_info": {
                                "awaiting_confirmation": result_state.get("awaiting_confirmation", False),
                                "has_video_analysis": bool(result_state.get("video_analysis")),
                                "has_image_analysis": bool(result_state.get("image_analysis")),
                                "has_generated_script": bool(result_state.get("generated_script")),
                                "num_batch_tasks": len(result_state.get("batch_tasks", [])),
                                "video_clips_count": len(result_state.get("video_clips", []))
                            }
                        }, ensure_ascii=False))
                
                # 如果有批量任务结果，发送
                if result_state.get("batch_results"):
                    await websocket.send_text(json.dumps({
                        "type": "batch_results",
                        "results": result_state["batch_results"]
                    }, ensure_ascii=False))
                
                # 发送完成标记
                await websocket.send_text(json.dumps({"type": "done"}))
                
            except Exception as workflow_error:
                print(f"❌ 工作流执行失败: {workflow_error}")
                import traceback
                traceback.print_exc()
                
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "error": f"处理失败：{str(workflow_error)}"
                }, ensure_ascii=False))
                
                await websocket.send_text(json.dumps({"type": "done"}))
            
    except WebSocketDisconnect:
        print("❌ WebSocket 连接已断开")
    except Exception as e:
        print(f"❌ WebSocket 错误: {e}")
        import traceback
        traceback.print_exc()
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": str(e)
            }, ensure_ascii=False))
        except:
            pass


@router.post("/chat")
async def chat(
    request: ChatRequest,
    user_id: int = Depends(require_auth)
):
    """
    HTTP 智能体聊天端点（非流式）- 使用 LangGraph 工作流
    """
    try:
        messages_data = [msg.dict() for msg in request.messages]
        last_message = messages_data[-1]["content"] if messages_data else ""
        
        # 执行工作流
        result_state = await video_creation_workflow.run(
            user_message=last_message,
            state={"user_id": user_id}
        )
        
        # 提取响应
        response_messages = result_state.get("messages", [])
        last_ai_message = None
        for msg in reversed(response_messages):
            if isinstance(msg, AIMessage):
                last_ai_message = msg
                break
        
        return {
            "success": True,
            "content": last_ai_message.content if last_ai_message else "处理完成",
            "state_info": {
                "awaiting_confirmation": result_state.get("awaiting_confirmation", False),
                "has_video_analysis": bool(result_state.get("video_analysis")),
                "has_image_analysis": bool(result_state.get("image_analysis")),
                "has_generated_script": bool(result_state.get("generated_script")),
                "batch_tasks": result_state.get("batch_tasks", []),
                "batch_results": result_state.get("batch_results", [])
            }
        }
        
    except Exception as e:
        print(f"❌ 聊天失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

