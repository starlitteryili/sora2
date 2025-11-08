"""
图片生成路由
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from ..middlewares.auth import require_auth
from ..services.nano_banana_service import nano_banana_service
from ..models.credits import CreditsModel

router = APIRouter(prefix="/api/images", tags=["图片"])

# 积分消耗常量
IMAGE_GENERATION_COST = 5


class GenerateKeyframeRequest(BaseModel):
    """生成关键帧请求"""
    prompt: str
    aspectRatio: str = "9:16"


class GenerateImageRequest(BaseModel):
    """生成图片请求"""
    prompt: str
    width: Optional[int] = 512
    height: Optional[int] = 512


class Image2ImageRequest(BaseModel):
    """图生图请求"""
    prompt: str
    reference_urls: List[str]
    aspectRatio: str = "auto"


@router.post("/generate/keyframe")
async def generate_keyframe_image(
    request: GenerateKeyframeRequest,
    user_id: int = Depends(require_auth)
):
    """生成高清关键帧（T2I2V流程）"""
    try:
        # 检查积分
        balance = await CreditsModel.get_balance(user_id)
        if balance < IMAGE_GENERATION_COST:
            raise HTTPException(status_code=402, detail="积分不足")
        
        # 生成图片
        result = await nano_banana_service.generate_image(
            prompt=request.prompt,
            aspect_ratio=request.aspectRatio
        )
        
        # 扣除积分
        await CreditsModel.deduct_credits(
            user_id,
            IMAGE_GENERATION_COST,
            f"生成关键帧: {request.prompt[:30]}"
        )
        
        return {
            "image_url": result['url'],
            "image_id": result['id'],
            "cost": IMAGE_GENERATION_COST
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate")
async def generate_image(
    request: GenerateImageRequest,
    user_id: int = Depends(require_auth)
):
    """直接生成图片"""
    try:
        # 检查积分
        balance = await CreditsModel.get_balance(user_id)
        if balance < IMAGE_GENERATION_COST:
            raise HTTPException(status_code=402, detail="积分不足")
        
        # 根据width和height计算aspect ratio
        aspect_ratio = "1:1"  # 默认1:1
        if request.width and request.height:
            ratio = request.width / request.height
            if ratio > 1.5:
                aspect_ratio = "16:9"
            elif ratio < 0.7:
                aspect_ratio = "9:16"
            elif 0.9 <= ratio <= 1.1:
                aspect_ratio = "1:1"
        
        # 生成图片
        result = await nano_banana_service.generate_image(
            prompt=request.prompt,
            aspect_ratio=aspect_ratio
        )
        
        # 扣除积分
        await CreditsModel.deduct_credits(
            user_id,
            IMAGE_GENERATION_COST,
            f"生成图片: {request.prompt[:30]}"
        )
        
        return {
            "image_url": result['url'],
            "image_id": result['id'],
            "cost": IMAGE_GENERATION_COST
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate/i2i")
async def image_to_image(
    request: Image2ImageRequest,
    user_id: int = Depends(require_auth)
):
    """图生图（Nano Banana）"""
    try:
        # 检查积分
        balance = await CreditsModel.get_balance(user_id)
        if balance < IMAGE_GENERATION_COST:
            raise HTTPException(status_code=402, detail="积分不足")
        
        # 生成图片（带参考图）
        result = await nano_banana_service.generate_image(
            prompt=request.prompt,
            aspect_ratio=request.aspectRatio,
            reference_urls=request.reference_urls
        )
        
        # 扣除积分
        await CreditsModel.deduct_credits(
            user_id,
            IMAGE_GENERATION_COST,
            f"图生图: {request.prompt[:30]}"
        )
        
        return {
            "image_url": result['url'],
            "image_id": result['id'],
            "cost": IMAGE_GENERATION_COST
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

