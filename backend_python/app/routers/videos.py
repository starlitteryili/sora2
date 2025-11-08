"""
视频路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import Optional, List
from pydantic import BaseModel
from ..middlewares.auth import require_auth, get_current_user_id, security
from ..models.video import VideoModel
from ..models.like import LikeModel
from ..models.favorite import FavoriteModel
from ..models.comment import CommentModel
from ..models.credits import CreditsModel
from ..services.sora_service import sora_service
from ..services.storage_service import storage_service
from ..services.cache_service import cache_service
from ..services.gemini_service import gemini_service
from ..services.nano_banana_service import nano_banana_service
from ..models.user import UserModel
from ..utils.validators import is_valid_prompt
from ..config.settings import get_settings
import json
import asyncio

router = APIRouter(prefix="/api/videos", tags=["视频"])
settings = get_settings()

# 积分消耗常量
VIDEO_GENERATION_COST_SINGLE = 19


class GenerateVideoRequest(BaseModel):
    """生成视频请求"""
    prompt: str
    url: Optional[str] = None
    aspectRatio: str = "9:16"
    duration: int = 15  # 默认15秒，可选10秒
    size: str = "large"  # 固定为large确保高清
    mode: str = "t2v"  # t2v(文本生成), i2v(图文生成), t2i2v(先图后视频)
    enableSuperResolve: bool = False
    useFreeTrial: bool = False  # 是否使用免费次数
    autoOptimize: bool = True  # 是否自动优化提示词
    videoType: Optional[str] = None  # 视频类型（marketing, education等）
    style: Optional[str] = None  # 视觉风格（cinematic, documentary等）
    market: Optional[str] = None  # 目标市场


class BatchGenerateRequest(BaseModel):
    """批量生成请求"""
    tasks: List[dict]  # 任务列表


class UploadVideoRequest(BaseModel):
    """上传视频请求"""
    videoUrl: str
    prompt: str


class PublishRequest(BaseModel):
    """发布请求"""
    videoIds: List[int]


class CommentRequest(BaseModel):
    """评论请求"""
    content: str


@router.post("/generate")
async def generate_video(
    request: GenerateVideoRequest,
    user_id: int = Depends(require_auth)
):
    """
    生成视频（支持3种模式：T2V、I2V、T2I2V）
    SSE流式响应
    """
    if not is_valid_prompt(request.prompt):
        raise HTTPException(status_code=400, detail="Invalid prompt")
    
    # 获取用户信息
    user = await UserModel.find_by_id(user_id)
    
    # 检查免费次数或积分
    use_free = False
    if request.useFreeTrial and user['free_quota'] > 0:
        # 使用免费次数
        use_free = True
        print(f"🆓 用户 {user_id} 使用免费次数 (剩余: {user['free_quota']})")
    else:
        # 检查积分
        has_enough = await CreditsModel.has_enough_credits(user_id, VIDEO_GENERATION_COST_SINGLE)
        if not has_enough:
            current_balance = await CreditsModel.get_balance(user_id)
            raise HTTPException(
                status_code=402,
                detail={
                    "error": "积分余额不足",
                    "required": VIDEO_GENERATION_COST_SINGLE,
                    "current": current_balance
                }
            )
    
    # SSE流式响应
    async def event_generator():
        try:
            # 发送初始进度
            yield f"data: {json.dumps({'type': 'init', 'id': 'init', 'progress': 0, 'status': 'running', 'message': '初始化...'})}\n\n"
            
            # 📝 第一步：处理提示词优化
            final_prompt = request.prompt
            prompt_chinese = request.prompt  # 中文提示词（给用户看）
            
            if request.autoOptimize:
                image_info = f"（含图片分析）" if request.url else ""
                yield f"data: {json.dumps({'type': 'progress', 'progress': 5, 'status': 'running', 'message': f'Qwen多模态AI专业提示词生成中{image_info}...'})}\n\n"
                
                # 使用新的Sora专业提示词生成（支持图片分析）
                prompt_result = await gemini_service.optimize_prompt_for_sora(
                    prompt=request.prompt,
                    image_url=request.url,  # 如果有图片，Qwen会基于图片生成专属提示词
                    video_type=request.videoType,
                    duration=request.duration,
                    aspect_ratio=request.aspectRatio
                )
                
                final_prompt = prompt_result["english"]  # 英文发给Sora
                prompt_chinese = prompt_result["chinese"]  # 中文给用户看
                
                print(f"🤖 Qwen VL多模态提示词生成:")
                print(f"   原始: {request.prompt[:50]}...")
                if request.url:
                    print(f"   🖼️ 参考图片: {request.url[:80]}...")
                print(f"   英文: {final_prompt[:80]}...")
                print(f"   中文: {prompt_chinese[:80]}...")
                
                # 发送优化后的提示词给前端显示
                yield f"data: {json.dumps({'type': 'prompt_optimized', 'english': final_prompt, 'chinese': prompt_chinese, 'message': '专业提示词已生成' + (f'（已结合图片内容）' if request.url else '')})}\n\n"
            
            # 🎯 第二步：根据模式处理参考图片
            final_image_url = None
            
            if request.mode == "t2v":
                # 模式A: 文本生成视频 (T2V)
                print('\n╔═══════════════════════════════════════════════════════════╗')
                print('║         📝 模式A: 文本生成视频 (T2V)                     ║')
                print('╚═══════════════════════════════════════════════════════════╝')
                final_image_url = None
                yield f"data: {json.dumps({'type': 'progress', 'progress': 10, 'status': 'running', 'message': '纯文本生成模式'})}\n\n"
                
            elif request.mode == "i2v":
                # 模式B: 图+文生成视频 (I2V)
                print('\n╔═══════════════════════════════════════════════════════════╗')
                print('║         🖼️  模式B: 图+文生成视频 (I2V)                   ║')
                print('╚═══════════════════════════════════════════════════════════╝')
                if not request.url:
                    raise Exception("I2V模式需要上传参考图片")
                
                # 转换图片URL为Sora2可访问的公共URL
                from ..utils.media_converter import convert_image_url
                print(f'📸 原始图片URL: {request.url}')
                yield f"data: {json.dumps({'type': 'progress', 'progress': 8, 'status': 'running', 'message': '正在上传参考图片到公共服务...'})}\n\n"
                final_image_url = await convert_image_url(request.url)
                print(f'✅ Sora2可访问的图片URL: {final_image_url}')
                yield f"data: {json.dumps({'type': 'progress', 'progress': 10, 'status': 'running', 'message': '图+文生成模式'})}\n\n"
                
            elif request.mode == "t2i2v":
                # 模式C: 先图后视频 (T2I2V)
                print('\n╔═══════════════════════════════════════════════════════════╗')
                print('║         🎨 模式C: 先图后视频 (T2I2V)                      ║')
                print('╚═══════════════════════════════════════════════════════════╝')
                
                # 第一步：使用Nano Banana生成图片
                yield f"data: {json.dumps({'type': 'progress', 'progress': 10, 'status': 'running', 'message': '步骤1: Nano Banana生成图片...'})}\n\n"
                
                async def image_progress_callback(progress_data):
                    progress_value = 10 + int(progress_data.get('progress', 0) * 0.3)
                    msg = f"生成图片中: {progress_data.get('progress', 0)}%"
                    yield f"data: {json.dumps({'type': 'progress', 'progress': progress_value, 'status': 'running', 'message': msg})}\n\n"
                
                image_result = await nano_banana_service.generate_image(
                    prompt=final_prompt,
                    aspect_ratio=request.aspectRatio,
                    progress_callback=image_progress_callback
                )
                final_image_url = image_result['url']
                print(f"✅ 图片生成成功: {final_image_url}")
                
                # 第二步：Qwen多模态基于生成的图片重新优化提示词
                yield f"data: {json.dumps({'type': 'progress', 'progress': 45, 'status': 'running', 'message': '步骤2: Qwen多模态基于图片生成专属视频提示词...'})}\n\n"
                
                prompt_result = await gemini_service.optimize_prompt_for_sora(
                    prompt=f"基于这张图片，生成视频：{final_prompt}",
                    image_url=final_image_url,  # 基于生成的图片进行专属提示词生成
                    video_type=request.videoType,
                    duration=request.duration,
                    aspect_ratio=request.aspectRatio
                )
                
                final_prompt = prompt_result["english"]
                prompt_chinese = prompt_result["chinese"]
                
                print(f"🤖 Qwen VL基于图片的专属视频提示词:")
                print(f"   🖼️ 图片URL: {final_image_url[:80]}...")
                print(f"   英文: {final_prompt[:100]}...")
                print(f"   中文: {prompt_chinese[:100]}...")
                
            else:
                raise Exception(f"不支持的模式: {request.mode}")
            
            # 创建视频记录
            video = await VideoModel.create(
                user_id=user_id,
                prompt=final_prompt,
                reference_image_url=final_image_url,
                aspect_ratio=request.aspectRatio,
                duration=request.duration,
                size=request.size
            )
            
            # 扣除积分或免费次数
            if use_free:
                await UserModel.decrease_free_quota(user_id)
                await UserModel.record_free_quota_usage(user_id, video['id'])
                print(f"🆓 已使用免费次数，视频 #{video['id']}")
            else:
                await CreditsModel.deduct_credits(
                    user_id,
                    VIDEO_GENERATION_COST_SINGLE,
                    f"生成视频 #{video['id']}",
                    video['id']
                )
                print(f"💰 已扣除 {VIDEO_GENERATION_COST_SINGLE} 积分")
            
            print(f"🎬 开始生成视频 #{video['id']} - 模式: {request.mode}")
            
            yield f"data: {json.dumps({'type': 'progress', 'progress': 50, 'status': 'running', 'videoId': video['id'], 'message': 'Sora开始生成视频...'})}\n\n"
            
            # 创建进度队列
            progress_queue = asyncio.Queue()
            generation_complete = asyncio.Event()
            
            # 定义Sora进度回调（普通async函数，不是generator）
            async def sora_progress_callback(progress_data):
                # 映射进度到50-100
                mapped_progress = 50 + int(progress_data['progress'] * 0.5)
                
                # 更新数据库
                await VideoModel.update_status(
                    video['id'],
                    progress_data['status'],
                    progress_data['progress'],
                    video_url=progress_data.get('results', [{}])[0].get('url') if progress_data.get('results') else None,
                    task_id=progress_data.get('id'),
                    failure_reason=progress_data.get('failure_reason'),
                    error_message=progress_data.get('error')
                )
                
                # 构建事件数据
                event_data = {
                    "type": "progress" if progress_data['status'] == "running" else progress_data['status'],
                    "id": progress_data['id'],
                    "videoId": video['id'],
                    "progress": mapped_progress,
                    "status": progress_data['status'],
                    "message": f"Sora生成中: {progress_data['progress']}%"
                }
                
                if progress_data['status'] == 'succeeded' and progress_data.get('results'):
                    event_data['results'] = progress_data['results']
                    event_data['progress'] = 100
                    event_data['message'] = '生成完成！'
                elif progress_data['status'] == 'failed':
                    event_data['error'] = progress_data.get('error', '生成失败')
                    # 退还积分
                    if not use_free:
                        await CreditsModel.add_credits(
                            user_id,
                            VIDEO_GENERATION_COST_SINGLE,
                            f"视频生成失败退款 - 视频 #{video['id']}",
                            'reward'
                        )
                
                # 将进度数据放入队列
                await progress_queue.put(event_data)
                
                # 如果完成或失败，设置完成标志
                if progress_data['status'] in ['succeeded', 'failed']:
                    generation_complete.set()
            
            # 启动Sora生成任务（后台运行）
            async def run_generation():
                try:
                    await sora_service.generate_video(
                        {
                            "prompt": final_prompt,
                            "url": final_image_url,
                            "aspectRatio": request.aspectRatio,
                            "duration": request.duration,
                            "size": request.size
                        },
                        sora_progress_callback
                    )
                except Exception as e:
                    print(f"❌ Sora生成异常: {e}")
                    await progress_queue.put({
                        "type": "error",
                        "status": "failed",
                        "error": str(e)
                    })
                    generation_complete.set()
            
            # 启动生成任务
            generation_task = asyncio.create_task(run_generation())
            
            # 从队列中读取并yield进度
            while not generation_complete.is_set() or not progress_queue.empty():
                try:
                    # 等待队列中有数据，但有超时
                    event_data = await asyncio.wait_for(progress_queue.get(), timeout=1.0)
                    yield f"data: {json.dumps(event_data)}\n\n"
                except asyncio.TimeoutError:
                    # 超时则继续循环
                    continue
            
            # 确保任务完成
            await generation_task
            
        except Exception as e:
            print(f"❌ 视频生成错误: {e}")
            # 退还积分
            if not use_free:
                try:
                    await CreditsModel.add_credits(
                        user_id,
                        VIDEO_GENERATION_COST_SINGLE,
                        f"系统错误退款",
                        'reward'
                    )
                except:
                    pass
            
            yield f"data: {json.dumps({'type': 'error', 'status': 'failed', 'error': str(e)})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/batch-status")
async def get_batch_status(
    taskIds: Optional[str] = None,
    user_id: int = Depends(require_auth)
):
    """
    查询批量任务状态
    taskIds: 逗号分隔的视频ID列表
    """
    if not taskIds:
        raise HTTPException(status_code=400, detail="taskIds parameter is required")
    
    # 解析taskIds
    try:
        task_ids = [int(id.strip()) for id in taskIds.split(',') if id.strip()]
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid taskIds format, must be comma-separated integers")
    
    if not task_ids:
        raise HTTPException(status_code=400, detail="taskIds must contain at least one valid ID")
    
    tasks = []
    for task_id in task_ids:
        video = await VideoModel.find_by_id(task_id)
        if video and video['user_id'] == user_id:
            tasks.append({
                "id": video['id'],
                "status": video.get('status', 'pending'),
                "progress": video.get('progress', 0),
                "videoUrl": video.get('video_url') or video.get('oss_url'),
                "error": video.get('error_message')
            })
    
    return {"tasks": tasks}


@router.post("/batch-download")
async def batch_download(
    request: PublishRequest,
    user_id: int = Depends(require_auth)
):
    """
    批量下载视频
    返回视频URL列表供前端下载
    """
    if not request.videoIds:
        raise HTTPException(status_code=400, detail="videoIds must be a non-empty array")
    
    videos = []
    for video_id in request.videoIds:
        video = await VideoModel.find_by_id(video_id)
        if video and video['user_id'] == user_id:
            video_url = video.get('video_url') or video.get('oss_url')
            if video_url:
                videos.append({
                    "id": video['id'],
                    "url": video_url,
                    "prompt": video.get('prompt', ''),
                    "filename": f"video_{video['id']}.mp4"
                })
    
    return {
        "message": f"Found {len(videos)} videos for download",
        "videos": videos
    }


@router.get("")
async def get_videos(
    page: int = 1,
    limit: int = 20,
    credentials = Depends(security)
):
    """获取视频列表"""
    user_id = await get_current_user_id(credentials)
    
    # 尝试从缓存获取
    cache_key = f"videos:page:{page}:limit:{limit}"
    cached_videos = await cache_service.get(cache_key)
    
    if cached_videos:
        videos = cached_videos
        print(f"📦 从缓存获取视频列表: page={page}")
    else:
        videos = await VideoModel.find_all(page, limit)
        # 缓存30分钟
        await cache_service.set(cache_key, videos, ttl=1800)
        print(f"💾 视频列表已缓存: page={page}")
    
    # 直接返回Sora URL，不使用代理
    videos_with_url = []
    for video in videos:
        # 直接返回原始URL
        video['video_url'] = video.get('video_url')
        video['oss_url'] = video.get('oss_url')
        
        # 如果已登录，添加点赞和收藏状态
        if user_id:
            video['isLiked'] = await LikeModel.is_liked_by_user(user_id, video['id'])
            video['isFavorited'] = await FavoriteModel.is_favorited_by_user(user_id, video['id'])
        
        videos_with_url.append(video)
    
    return {"videos": videos_with_url}


@router.get("/community")
async def get_community_videos(
    page: int = 1,
    limit: int = 20,
    credentials = Depends(security)
):
    """获取社区公开视频"""
    user_id = await get_current_user_id(credentials)
    
    # 获取公开视频（is_public=true）
    videos = await VideoModel.find_all(page, limit)
    
    # 过滤出公开视频
    public_videos = [v for v in videos if v.get('is_public')]
    
    # 直接返回URL
    for video in public_videos:
        video['video_url'] = video.get('video_url')
        video['oss_url'] = video.get('oss_url')
    
    return {"videos": public_videos}


@router.get("/{video_id}")
async def get_video_by_id(
    video_id: int,
    credentials = Depends(security)
):
    """获取视频详情"""
    user_id = await get_current_user_id(credentials)
    
    # 尝试从缓存获取
    cache_key = f"video:{video_id}"
    video = await cache_service.get(cache_key)
    
    if not video:
        video = await VideoModel.find_by_id(video_id)
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        # 缓存1小时
        await cache_service.set(cache_key, video, ttl=3600)
    
    # 直接返回原始URL
    video['video_url'] = video.get('video_url')
    video['oss_url'] = video.get('oss_url')
    
    # 如果已登录，添加点赞和收藏状态
    if user_id:
        video['isLiked'] = await LikeModel.is_liked_by_user(user_id, video_id)
        video['isFavorited'] = await FavoriteModel.is_favorited_by_user(user_id, video_id)
    
    return video


@router.delete("/{video_id}")
async def delete_video(
    video_id: int,
    user_id: int = Depends(require_auth)
):
    """删除视频"""
    video = await VideoModel.find_by_id(video_id)
    
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    if video['user_id'] != user_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # 删除本地文件（如果是本地存储）
    if video.get('oss_url') and 'lumiart.cloud' in video.get('oss_url'):
        await storage_service.delete_video(video['oss_url'])
    
    # 删除数据库记录
    await VideoModel.delete(video_id, user_id)
    
    # 清除缓存
    await cache_service.delete(f"video:{video_id}")
    await cache_service.clear_pattern("videos:page:*")
    
    return {"message": "Video deleted successfully"}


@router.post("/{video_id}/like")
async def toggle_like(
    video_id: int,
    user_id: int = Depends(require_auth)
):
    """点赞/取消点赞"""
    is_liked = await LikeModel.toggle(user_id, video_id)
    
    # 更新视频点赞数
    await VideoModel.increment_count(video_id, 'likes_count', 1 if is_liked else -1)
    
    return {"isLiked": is_liked}


@router.post("/{video_id}/favorite")
async def toggle_favorite(
    video_id: int,
    user_id: int = Depends(require_auth)
):
    """收藏/取消收藏"""
    is_favorited = await FavoriteModel.toggle(user_id, video_id)
    
    # 更新视频收藏数
    await VideoModel.increment_count(video_id, 'favorites_count', 1 if is_favorited else -1)
    
    return {"isFavorited": is_favorited}


@router.get("/{video_id}/comments")
async def get_comments(
    video_id: int,
    page: int = 1,
    limit: int = 20
):
    """获取评论列表"""
    comments = await CommentModel.find_by_video_id(video_id, page, limit)
    return {"comments": comments}


@router.post("/{video_id}/comments")
async def create_comment(
    video_id: int,
    request: CommentRequest,
    user_id: int = Depends(require_auth)
):
    """发表评论"""
    content = request.content.strip()
    
    if not content:
        raise HTTPException(status_code=400, detail="Comment content is required")
    
    if len(content) > 500:
        raise HTTPException(status_code=400, detail="Comment is too long")
    
    comment = await CommentModel.create(user_id, video_id, content)
    
    # 更新视频评论数
    await VideoModel.increment_count(video_id, 'comments_count', 1)
    
    return {"comment": comment}


@router.post("/publish/community")
async def publish_to_community(
    request: PublishRequest,
    user_id: int = Depends(require_auth)
):
    """发布到社区"""
    if not request.videoIds:
        raise HTTPException(status_code=400, detail="videoIds must be a non-empty array")
    
    affected_rows = await VideoModel.publish_to_community(request.videoIds, user_id)
    
    return {
        "message": "Videos published successfully",
        "affectedRows": affected_rows
    }


@router.post("/unpublish/community")
async def unpublish_from_community(
    request: PublishRequest,
    user_id: int = Depends(require_auth)
):
    """从社区取消发布"""
    if not request.videoIds:
        raise HTTPException(status_code=400, detail="videoIds must be a non-empty array")
    
    affected_rows = await VideoModel.unpublish_from_community(request.videoIds, user_id)
    
    return {
        "message": "Videos unpublished successfully",
        "affectedRows": affected_rows
    }


@router.post("/upload")
async def upload_user_video(
    request: UploadVideoRequest,
    user_id: int = Depends(require_auth)
):
    """上传用户视频"""
    if not request.videoUrl or not request.prompt:
        raise HTTPException(status_code=400, detail="videoUrl and prompt are required")
    
    video = await VideoModel.create(
        user_id=user_id,
        prompt=request.prompt
    )
    
    await VideoModel.update_status(
        video['id'],
        'succeeded',
        100,
        video_url=request.videoUrl,
        oss_url=request.videoUrl
    )
    
    return {
        "message": "Video uploaded successfully",
        "video": {
            "id": video['id'],
            "video_url": request.videoUrl,
            "oss_url": request.videoUrl,
            "prompt": request.prompt
        }
    }


@router.post("/batch-generate")
async def batch_generate(
    request: BatchGenerateRequest,
    user_id: int = Depends(require_auth)
):
    """
    批量生成视频
    支持并行生成多个视频任务
    """
    if not request.tasks or len(request.tasks) == 0:
        raise HTTPException(status_code=400, detail="tasks must be a non-empty array")
    
    if len(request.tasks) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 tasks per batch")
    
    # 获取用户信息
    user = await UserModel.find_by_id(user_id)
    
    # 计算总积分消耗
    total_cost = len(request.tasks) * VIDEO_GENERATION_COST_SINGLE
    has_enough = await CreditsModel.has_enough_credits(user_id, total_cost)
    
    if not has_enough:
        current_balance = await CreditsModel.get_balance(user_id)
        raise HTTPException(
            status_code=402,
            detail={
                "error": "积分余额不足",
                "required": total_cost,
                "current": current_balance,
                "tasks": len(request.tasks)
            }
        )
    
    # 创建所有视频记录
    video_ids = []
    for task in request.tasks:
        # 优化提示词（如果需要）
        final_prompt = task.get('prompt', '')
        prompt_chinese = final_prompt
        
        if task.get('autoOptimize', True) and final_prompt:
            try:
                prompt_result = await gemini_service.optimize_prompt_for_sora(
                    prompt=final_prompt,
                    image_url=task.get('url'),
                    video_type=task.get('videoType'),
                    duration=task.get('duration', 15),
                    aspect_ratio=task.get('aspectRatio', '9:16')
                )
                final_prompt = prompt_result["english"]  # 英文发给Sora
                prompt_chinese = prompt_result["chinese"]  # 中文存储
                print(f"🤖 批量任务提示词优化: {prompt_chinese[:50]}...")
            except Exception as e:
                print(f"⚠️ 提示词优化失败，使用原提示词: {e}")
                pass  # 如果优化失败，使用原提示词
        
        video = await VideoModel.create(
            user_id=user_id,
            prompt=final_prompt,
            reference_image_url=task.get('url'),
            aspect_ratio=task.get('aspectRatio', '9:16'),
            duration=task.get('duration', 15),
            size='large'  # 确保高清
        )
        video_ids.append(video['id'])
    
    # 扣除积分
    await CreditsModel.deduct_credits(
        user_id,
        total_cost,
        f"批量生成{len(request.tasks)}个视频",
        None
    )
    
    print(f"🎬 批量生成 {len(request.tasks)} 个视频任务 - 用户: {user_id}")
    print(f"💰 已扣除 {total_cost} 积分")
    
    # 在后台异步生成所有视频
    async def process_batch():
        for i, (video_id, task) in enumerate(zip(video_ids, request.tasks)):
            try:
                # 从数据库读取视频记录（包含优化后的提示词）
                video = await VideoModel.find_by_id(video_id)
                if not video:
                    print(f"❌ 找不到视频记录 #{video_id}")
                    continue
                
                # 调用Sora生成（使用数据库中保存的优化后提示词）
                await sora_service.generate_video(
                    {
                        "prompt": video['prompt'],  # 使用已优化的英文提示词
                        "url": video.get('reference_image_url'),
                        "aspectRatio": video['aspect_ratio'],
                        "duration": video['duration'],
                        "size": "large"
                    },
                    lambda progress: VideoModel.update_status(
                        video_id,
                        progress['status'],
                        progress['progress'],
                        video_url=progress.get('results', [{}])[0].get('url') if progress.get('results') else None
                    )
                )
            except Exception as e:
                print(f"❌ 批量任务 {i+1}/{len(request.tasks)} 失败: {e}")
                await VideoModel.update_status(
                    video_id,
                    'failed',
                    0,
                    error_message=str(e)
                )
    
    # 启动后台任务
    asyncio.create_task(process_batch())
    
    return {
        "message": f"Batch generation started for {len(request.tasks)} videos",
        "taskIds": video_ids,
        "totalCost": total_cost
    }

