"""
评论路由
"""
from fastapi import APIRouter, Depends, HTTPException
from ..middlewares.auth import require_auth
from ..models.comment import CommentModel
from ..models.video import VideoModel

router = APIRouter(prefix="/api/comments", tags=["评论"])


@router.delete("/{comment_id}")
async def delete_comment(
    comment_id: int,
    user_id: int = Depends(require_auth)
):
    """删除评论"""
    comment = await CommentModel.find_by_id(comment_id)
    
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    deleted = await CommentModel.delete(comment_id, user_id)
    
    if not deleted:
        raise HTTPException(status_code=403, detail="Not authorized to delete this comment")
    
    # 更新视频评论数
    await VideoModel.increment_count(comment['video_id'], 'comments_count', -1)
    
    return {"message": "Comment deleted successfully"}

