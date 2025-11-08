"""
灵感广场路由
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ..middlewares.auth import require_auth, get_current_user_id, security
from ..models.template import InspirationPostModel
from ..services.gemini_service import gemini_service

router = APIRouter(prefix="/api/inspiration", tags=["灵感广场"])


class CreateInspirationPostRequest(BaseModel):
    """创建灵感广场作品请求"""
    videoId: int
    title: str
    description: str
    finalPrompt: str


@router.get("/posts")
async def get_inspiration_posts(
    page: int = 1,
    limit: int = 20,
    credentials = Depends(security)
):
    """获取灵感广场作品列表（瀑布流）"""
    posts = await InspirationPostModel.find_all(page, limit, approved_only=True)
    
    return {"posts": posts}


@router.get("/posts/{post_id}")
async def get_inspiration_post_detail(post_id: int):
    """获取灵感广场作品详情"""
    post = await InspirationPostModel.find_by_id(post_id)
    
    if not post:
        raise HTTPException(status_code=404, detail="作品不存在")
    
    # 增加浏览量
    await InspirationPostModel.increment_view(post_id)
    
    return post


@router.post("/posts")
async def create_inspiration_post(
    request: CreateInspirationPostRequest,
    user_id: int = Depends(require_auth)
):
    """创建灵感广场作品（用户分享作品）"""
    # 🤖 使用Gemini生成提示词分析
    prompt_analysis = await gemini_service.analyze_prompt(request.finalPrompt)
    
    post = await InspirationPostModel.create(
        video_id=request.videoId,
        title=request.title,
        description=request.description,
        final_prompt=request.finalPrompt,
        prompt_analysis=prompt_analysis
    )
    
    return {
        "success": True,
        "postId": post['id'],
        "message": "作品已提交，等待审核"
    }


@router.post("/posts/{post_id}/share")
async def share_inspiration_post(post_id: int):
    """分享灵感广场作品"""
    post = await InspirationPostModel.find_by_id(post_id)
    
    if not post:
        raise HTTPException(status_code=404, detail="作品不存在")
    
    # 增加分享量
    await InspirationPostModel.increment_share(post_id)
    
    return {"success": True}

