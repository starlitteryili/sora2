"""
模板市场路由
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict
from pydantic import BaseModel
from ..middlewares.auth import require_auth, get_current_user_id, security
from ..models.template import TemplateModel
from ..services.gemini_service import gemini_service
from ..services.sora_service import sora_service
from ..models.video import VideoModel
from ..models.user import UserModel
from ..models.credits import CreditsModel

router = APIRouter(prefix="/api/templates", tags=["模板市场"])


class UseTemplateRequest(BaseModel):
    """使用模板请求"""
    templateId: int
    userInput: str  # 用户的简短需求
    variables: Dict[str, str] = {}  # 用户填写的模板变量
    imageUrl: str = None  # 用户上传的图片（可选）
    aspectRatio: str = None  # 覆盖模板默认比例（可选）
    useFreeTrial: bool = False


@router.get("")
async def get_templates(
    category: str = None,
    page: int = 1,
    limit: int = 20
):
    """获取模板列表"""
    templates = await TemplateModel.find_all(category, page, limit)
    return {"templates": templates}


@router.get("/featured")
async def get_featured_templates(limit: int = 10):
    """获取推荐模板"""
    templates = await TemplateModel.get_featured_templates(limit)
    return {"templates": templates}


@router.get("/search")
async def search_templates(keyword: str, limit: int = 20):
    """搜索模板"""
    templates = await TemplateModel.search_templates(keyword, limit)
    return {"templates": templates}


@router.get("/{template_id}")
async def get_template_detail(template_id: int):
    """获取模板详情"""
    template = await TemplateModel.find_by_id(template_id)
    
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    
    # 获取模板变量
    variables = await TemplateModel.get_variables(template_id)
    
    return {
        **template,
        "variables": variables
    }


@router.post("/use")
async def use_template(
    request: UseTemplateRequest,
    user_id: int = Depends(require_auth)
):
    """
    使用模板生成视频（一键同款）
    这是模板市场的核心功能
    """
    # 获取模板
    template = await TemplateModel.find_by_id(request.templateId)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    
    # 获取用户信息
    user = await UserModel.find_by_id(user_id)
    
    # 检查免费次数或积分
    VIDEO_GENERATION_COST_SINGLE = 19
    use_free = False
    
    if request.useFreeTrial and user['free_quota'] > 0:
        # 使用免费次数
        use_free = True
    else:
        # 检查积分
        has_enough = await CreditsModel.has_enough_credits(user_id, VIDEO_GENERATION_COST_SINGLE)
        if not has_enough:
            current_balance = await CreditsModel.get_balance(user_id)
            raise HTTPException(
                status_code=402,
                detail={
                    "error": "积分不足",
                    "required": VIDEO_GENERATION_COST_SINGLE,
                    "current": current_balance
                }
            )
    
    # 🤖 使用Gemini智能填充模板
    print(f"\n🎨 使用模板 {template['name']} 生成视频")
    print(f"   用户输入: {request.userInput}")
    
    final_prompt = await gemini_service.fill_template(
        template=template['prompt_template'],
        user_input=request.userInput,
        variables=request.variables
    )
    
    print(f"   最终提示词: {final_prompt[:100]}...")
    
    # 扣除积分或免费次数
    if use_free:
        await UserModel.decrease_free_quota(user_id)
        print(f"   使用免费次数")
    else:
        await CreditsModel.deduct_credits(
            user_id,
            VIDEO_GENERATION_COST_SINGLE,
            f"使用模板生成视频: {template['name']}"
        )
        print(f"   扣除积分: {VIDEO_GENERATION_COST_SINGLE}")
    
    # 创建视频记录
    video = await VideoModel.create(
        user_id=user_id,
        prompt=final_prompt,
        reference_image_url=request.imageUrl,
        aspect_ratio=request.aspectRatio or template['aspect_ratio'],
        duration=template['duration']
    )
    
    # 记录使用了哪个模板
    # TODO: 更新video表添加template_id字段
    
    # 增加模板使用次数
    await TemplateModel.increment_usage(request.templateId)
    
    # 异步生成视频
    import asyncio
    
    async def generate_in_background():
        try:
            async def progress_callback(progress_data):
                await VideoModel.update_status(
                    video['id'],
                    progress_data['status'],
                    progress_data['progress'],
                    video_url=progress_data.get('results', [{}])[0].get('url') if progress_data.get('results') else None,
                    task_id=progress_data.get('id'),
                    failure_reason=progress_data.get('failure_reason'),
                    error_message=progress_data.get('error')
                )
            
            await sora_service.generate_video(
                {
                    "prompt": final_prompt,
                    "url": request.imageUrl,
                    "aspectRatio": request.aspectRatio or template['aspect_ratio'],
                    "duration": template['duration'],
                    "size": "large"
                },
                progress_callback
            )
        except Exception as e:
            print(f"❌ 模板视频生成失败: {e}")
            # 退还积分
            if not use_free:
                await CreditsModel.add_credits(
                    user_id,
                    VIDEO_GENERATION_COST_SINGLE,
                    f"模板视频生成失败退款",
                    'reward'
                )
    
    asyncio.create_task(generate_in_background())
    
    return {
        "success": True,
        "videoId": video['id'],
        "message": "视频正在生成中，请稍后在任务中心查看"
    }

