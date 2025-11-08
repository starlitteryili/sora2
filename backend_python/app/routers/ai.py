"""
AI路由
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from ..services.gemini_service import gemini_service
from ..services.video_analysis_service import video_analysis_service
import tempfile
import os

router = APIRouter(prefix="/api/ai", tags=["AI"])


class OptimizePromptRequest(BaseModel):
    """优化提示词请求"""
    prompt: str
    imageUrl: Optional[str] = None
    videoType: Optional[str] = None
    duration: int = 15
    aspectRatio: str = "9:16"


class AnalyzeVideoRequest(BaseModel):
    """分析视频请求"""
    videoUrl: str
    language: str = "zh"  # zh: 中文, en: 英文
    imageUrl: Optional[str] = None


class GenerateScriptFromVideoRequest(BaseModel):
    """根据视频生成脚本请求"""
    videoScript: str
    imageUrl: str
    language: str = "zh"
    videoType: Optional[str] = None
    duration: int = 15
    aspectRatio: str = "9:16"


@router.post("/optimize-prompt")
async def optimize_prompt(request: OptimizePromptRequest):
    """
    使用Gemini 2.5生成专业Sora提示词
    """
    prompt = request.prompt
    
    if not prompt or len(prompt.strip()) == 0:
        raise HTTPException(status_code=400, detail="请提供有效的提示词")
    
    if len(prompt) > 2000:
        raise HTTPException(status_code=400, detail="提示词长度不能超过2000字符")
    
    print(f"📝 Qwen VL提示词优化请求:")
    print(f"   原始: {prompt[:80]}...")
    print(f"   类型: {request.videoType}, 时长: {request.duration}s, 比例: {request.aspectRatio}")
    if request.imageUrl:
        print(f"   图片: {request.imageUrl[:80]}...")
    
    try:
        # 调用Qwen服务生成专业提示词
        result = await gemini_service.optimize_prompt_for_sora(
            prompt=prompt,
            image_url=request.imageUrl,
            video_type=request.videoType,
            duration=request.duration,
            aspect_ratio=request.aspectRatio
        )
        
        print(f"✅ Qwen生成成功:")
        print(f"   英文: {result['english'][:100]}...")
        print(f"   中文: {result['chinese'][:100]}...")
        
        return {
            "success": True,
            "originalPrompt": prompt,
            "english": result['english'],
            "chinese": result['chinese'],
            "source": "qwen-vl-235b"
        }
    except Exception as e:
        print(f"❌ Qwen优化失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e) or "AI服务暂时不可用"
        )


@router.post("/analyze-video")
async def analyze_video(request: AnalyzeVideoRequest):
    """
    使用Qwen3分析视频内容，提取脚本信息
    支持中英文分析
    """
    print(f"🎬 视频分析请求:")
    print(f"   视频URL: {request.videoUrl[:100]}...")
    print(f"   语言: {request.language}")
    if request.imageUrl:
        print(f"   参考图片: {request.imageUrl[:100]}...")
    
    try:
        result = await video_analysis_service.analyze_video(
            video_url=request.videoUrl,
            language=request.language,
            image_url=request.imageUrl
        )
        
        if result.get("success"):
            print(f"✅ 视频分析成功")
            return result
        else:
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "视频分析失败")
            )
    except Exception as e:
        print(f"❌ 视频分析失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e) or "视频分析服务暂时不可用"
        )


@router.post("/generate-script-from-video")
async def generate_script_from_video(request: GenerateScriptFromVideoRequest):
    """
    根据视频脚本分析和参考图片生成新的视频脚本
    返回中英文双语脚本
    """
    print(f"📝 脚本生成请求:")
    print(f"   原脚本长度: {len(request.videoScript)}")
    print(f"   参考图片: {request.imageUrl[:100]}...")
    print(f"   语言: {request.language}")
    
    try:
        result = await video_analysis_service.generate_script_from_video_and_image(
            video_script=request.videoScript,
            image_url=request.imageUrl,
            language=request.language,
            video_type=request.videoType,
            duration=request.duration,
            aspect_ratio=request.aspectRatio
        )
        
        if result.get("success"):
            print(f"✅ 脚本生成成功")
            return result
        else:
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "脚本生成失败")
            )
    except Exception as e:
        print(f"❌ 脚本生成失败: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e) or "脚本生成服务暂时不可用"
        )

