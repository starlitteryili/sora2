"""
下载代理路由
"""
import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/api/download", tags=["下载"])


@router.get("/proxy")
async def proxy_download(url: str):
    """代理下载视频，解决跨域问题"""
    if not url:
        raise HTTPException(status_code=400, detail="缺少url参数")
    
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            # 流式返回视频内容
            async def stream_content():
                async for chunk in response.aiter_bytes(chunk_size=8192):
                    yield chunk
            
            return StreamingResponse(
                stream_content(),
                media_type=response.headers.get("content-type", "video/mp4"),
                headers={
                    "Content-Disposition": f"attachment; filename=video.mp4",
                    "Access-Control-Allow-Origin": "*"
                }
            )
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail="下载失败")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"代理下载失败: {str(e)}")

