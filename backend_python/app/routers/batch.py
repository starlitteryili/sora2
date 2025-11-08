"""
批量生成路由
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict
from pydantic import BaseModel
from ..middlewares.auth import require_auth
from ..services.batch_generation_service import batch_generation_service
from ..models.batch_task import BatchTaskModel
from ..models.video import VideoModel

router = APIRouter(prefix="/api/batch", tags=["批量生成"])


class CreateBatchTask1toNRequest(BaseModel):
    """创建1:N批量任务请求"""
    taskName: str
    basePrompt: str
    baseImageUrl: str
    count: int
    aspectRatio: str = "9:16"
    duration: int = 15
    productCategory: str = None


class CreateBatchTaskNtoNRequest(BaseModel):
    """创建N:N批量任务请求"""
    taskName: str
    items: List[Dict[str, str]]  # [{"prompt": "...", "imageUrl": "..."}, ...]
    aspectRatio: str = "9:16"
    duration: int = 15


class BatchDownloadRequest(BaseModel):
    """批量下载请求"""
    taskIds: List[int] = None
    videoIds: List[int] = None


@router.post("/create-1-to-n")
async def create_batch_task_1_to_n(
    request: CreateBatchTask1toNRequest,
    user_id: int = Depends(require_auth)
):
    """创建1:N批量任务（单素材批量营销）"""
    if request.count < 2 or request.count > 30:
        raise HTTPException(status_code=400, detail="生成数量必须在2-30之间")
    
    try:
        batch_task = await batch_generation_service.create_batch_task_1_to_n(
            user_id=user_id,
            task_name=request.taskName,
            base_prompt=request.basePrompt,
            base_image_url=request.baseImageUrl,
            count=request.count,
            aspect_ratio=request.aspectRatio,
            duration=request.duration,
            product_category=request.productCategory
        )
        
        return {
            "success": True,
            "taskId": batch_task['id'],
            "totalCount": batch_task['total_count'],
            "creditsConsumed": batch_task['credits_consumed'],
            "message": "批量任务已创建，正在后台生成中..."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-n-to-n")
async def create_batch_task_n_to_n(
    request: CreateBatchTaskNtoNRequest,
    user_id: int = Depends(require_auth)
):
    """创建N:N批量任务（多素材一一对应）"""
    count = len(request.items)
    
    if count < 2 or count > 30:
        raise HTTPException(status_code=400, detail="素材数量必须在2-30之间")
    
    try:
        batch_task = await batch_generation_service.create_batch_task_n_to_n(
            user_id=user_id,
            task_name=request.taskName,
            items=request.items,
            aspect_ratio=request.aspectRatio,
            duration=request.duration
        )
        
        return {
            "success": True,
            "taskId": batch_task['id'],
            "totalCount": batch_task['total_count'],
            "creditsConsumed": batch_task['credits_consumed'],
            "message": "批量任务已创建，正在后台生成中..."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tasks")
async def get_batch_tasks(
    page: int = 1,
    limit: int = 20,
    user_id: int = Depends(require_auth)
):
    """获取批量任务列表"""
    tasks = await BatchTaskModel.find_by_user_id(user_id, page, limit)
    
    # 为每个任务添加详细信息
    tasks_with_details = []
    for task in tasks:
        # 获取任务的视频列表
        videos = await BatchTaskModel.get_videos_by_task_id(task['id'])
        
        # 计算剩余时间
        time_remaining = None
        if task['expires_at']:
            from datetime import datetime
            remaining_seconds = (task['expires_at'] - datetime.utcnow()).total_seconds()
            if remaining_seconds > 0:
                hours = int(remaining_seconds // 3600)
                minutes = int((remaining_seconds % 3600) // 60)
                seconds = int(remaining_seconds % 60)
                time_remaining = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        
        tasks_with_details.append({
            **task,
            "videos": videos,
            "timeRemaining": time_remaining
        })
    
    return {"tasks": tasks_with_details}


@router.get("/tasks/{task_id}")
async def get_batch_task_detail(
    task_id: int,
    user_id: int = Depends(require_auth)
):
    """获取批量任务详情"""
    task = await BatchTaskModel.find_by_id(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task['user_id'] != user_id:
        raise HTTPException(status_code=403, detail="无权访问此任务")
    
    # 获取视频列表
    videos = await BatchTaskModel.get_videos_by_task_id(task_id)
    
    # 计算剩余时间
    time_remaining = None
    if task['expires_at']:
        from datetime import datetime
        remaining_seconds = (task['expires_at'] - datetime.utcnow()).total_seconds()
        if remaining_seconds > 0:
            hours = int(remaining_seconds // 3600)
            minutes = int((remaining_seconds % 3600) // 60)
            seconds = int(remaining_seconds % 60)
            time_remaining = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    return {
        **task,
        "videos": videos,
        "timeRemaining": time_remaining
    }


@router.post("/download")
async def batch_download(
    request: BatchDownloadRequest,
    user_id: int = Depends(require_auth)
):
    """批量下载视频（返回ZIP）"""
    # TODO: 实现批量打包下载
    raise HTTPException(status_code=501, detail="批量下载功能开发中...")


@router.delete("/tasks/{task_id}")
async def delete_batch_task(
    task_id: int,
    user_id: int = Depends(require_auth)
):
    """删除批量任务"""
    task = await BatchTaskModel.find_by_id(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task['user_id'] != user_id:
        raise HTTPException(status_code=403, detail="无权删除此任务")
    
    # 删除任务相关的视频
    videos = await BatchTaskModel.get_videos_by_task_id(task_id)
    for video in videos:
        await VideoModel.delete(video['id'], user_id)
    
    # TODO: 删除batch_task记录
    
    return {"message": "批量任务已删除"}

