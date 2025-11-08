"use client";

import { useState, useEffect, useRef } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { videosApi } from '@/lib/api/videos';
import { commentsApi } from '@/lib/api/comments';
import { Video, Comment } from '@/lib/types';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Heart, Star, MessageCircle, Share2, Trash2, ArrowLeft } from 'lucide-react';
import { useAuth } from '@/store/AuthContext';
import { useToast } from '@/hooks/use-toast';
import { Shader, ChromaFlow, Swirl } from "shaders/react";
import { CustomCursor } from "@/components/custom-cursor";
import { GrainOverlay } from "@/components/grain-overlay";
import { MagneticButton } from "@/components/magnetic-button";
import Link from "next/link";

export default function VideoDetailPage() {
  const router = useRouter();
  const params = useParams();
  const { user } = useAuth();
  const { toast } = useToast();

  const videoId = Number(params.id);

  const [video, setVideo] = useState<Video | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [newComment, setNewComment] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const shaderContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadVideo();
    loadComments();
  }, [videoId]);

  useEffect(() => {
    const checkShaderReady = () => {
      if (shaderContainerRef.current) {
        const canvas = shaderContainerRef.current.querySelector("canvas")
        if (canvas && canvas.width > 0 && canvas.height > 0) {
          setIsLoaded(true)
          return true
        }
      }
      return false
    }

    if (checkShaderReady()) return

    const intervalId = setInterval(() => {
      if (checkShaderReady()) {
        clearInterval(intervalId)
      }
    }, 100)

    const fallbackTimer = setTimeout(() => {
      setIsLoaded(true)
    }, 1500)

    return () => {
      clearInterval(intervalId)
      clearTimeout(fallbackTimer)
    }
  }, []);

  const loadVideo = async () => {
    try {
      const data = await videosApi.getVideoById(videoId);
      setVideo(data);
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '加载视频失败',
        variant: 'destructive',
      });
    } finally {
      setLoading(false);
    }
  };

  const loadComments = async () => {
    try {
      const response = await commentsApi.getComments(videoId, 1, 50);
      setComments(response.comments);
    } catch (error: any) {
      console.error('Failed to load comments:', error);
    }
  };

  const handleLike = async () => {
    if (!user) {
      router.push('/login');
      return;
    }

    if (!video) return;

    try {
      const response = await videosApi.toggleLike(videoId);
      setVideo({
        ...video,
        isLiked: response.isLiked,
        likes_count: video.likes_count + (response.isLiked ? 1 : -1),
      });
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '操作失败',
        variant: 'destructive',
      });
    }
  };

  const handleFavorite = async () => {
    if (!user) {
      router.push('/login');
      return;
    }

    if (!video) return;

    try {
      const response = await videosApi.toggleFavorite(videoId);
      setVideo({
        ...video,
        isFavorited: response.isFavorited,
        favorites_count: video.favorites_count + (response.isFavorited ? 1 : -1),
      });
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '操作失败',
        variant: 'destructive',
      });
    }
  };

  const handleShare = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      toast({
        title: '成功',
        description: '链接已复制到剪贴板',
      });
    } catch (error) {
      toast({
        title: '错误',
        description: '复制失败',
        variant: 'destructive',
      });
    }
  };

  const handleDownloadVideo = async () => {
    // 优先使用 video_url（Sora原始URL），因为 oss_url 可能过期或无效
    const videoUrl = video?.video_url || video?.oss_url;
    
    if (!videoUrl) {
      toast({
        title: '错误',
        description: '视频URL不可用',
        variant: 'destructive',
      });
      return;
    }
    
    // 检查URL是否有效
    if (videoUrl.includes('example.com')) {
      toast({
        title: '错误',
        description: '视频URL无效，请重新生成视频',
        variant: 'destructive',
      });
      return;
    }

    toast({
      title: '开始下载',
      description: '正在准备下载视频，请稍候...',
    });

    // 方法1: 尝试使用阿里云 OSS 的下载参数
    try {
      const ossUrl = new URL(videoUrl);
      ossUrl.searchParams.set('response-content-disposition', `attachment; filename="sora-video-${video.id}.mp4"`);
      
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = ossUrl.toString();
      a.download = `sora-video-${video.id}.mp4`;
      
      document.body.appendChild(a);
      a.click();
      
      // 延迟删除，确保点击已触发
      setTimeout(() => {
        document.body.removeChild(a);
      }, 100);

      toast({
        title: '下载开始',
        description: '视频已开始下载，请查看浏览器下载栏',
      });
      
      return;
    } catch (error) {
      console.log('方法1失败，尝试方法2');
    }

    // 方法2: 使用后端代理下载
    try {
      const proxyUrl = `${process.env.NEXT_PUBLIC_API_URL}/api/download/proxy?url=${encodeURIComponent(videoUrl)}`;
      
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = proxyUrl;
      a.download = `sora-video-${video.id}.mp4`;
      
      document.body.appendChild(a);
      a.click();
      
      setTimeout(() => {
        document.body.removeChild(a);
      }, 100);

      toast({
        title: '下载开始',
        description: '通过代理服务器下载，请稍候...',
      });
      
      return;
    } catch (error) {
      console.log('方法2失败，尝试方法3');
    }

    // 方法3: 直接打开链接（浏览器可能会在新标签页播放）
    try {
      window.open(videoUrl, '_blank');
      
      toast({
        title: '已打开视频',
        description: '如需下载，请右键点击视频播放器选择"将视频另存为"',
      });
    } catch (error) {
      toast({
        title: '无法下载',
        description: '请右键点击当前页面的视频播放器，选择"将视频另存为"',
        variant: 'destructive',
      });
    }
  };

  const handleSubmitComment = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!user) {
      router.push('/login');
      return;
    }

    if (!newComment.trim()) {
      toast({
        title: '错误',
        description: '请输入评论内容',
        variant: 'destructive',
      });
      return;
    }

    try {
      setSubmitting(true);
      const response = await commentsApi.createComment(videoId, newComment.trim());
      setComments([response.comment, ...comments]);
      setNewComment('');
      if (video) {
        setVideo({
          ...video,
          comments_count: video.comments_count + 1,
        });
      }
      toast({
        title: '成功',
        description: '评论发表成功',
      });
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '评论失败',
        variant: 'destructive',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteComment = async (commentId: number) => {
    try {
      await commentsApi.deleteComment(commentId);
      setComments(comments.filter((c) => c.id !== commentId));
      if (video) {
        setVideo({
          ...video,
          comments_count: video.comments_count - 1,
        });
      }
      toast({
        title: '成功',
        description: '评论已删除',
      });
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '删除失败',
        variant: 'destructive',
      });
    }
  };

  const handleDeleteVideo = async () => {
    if (!confirm('确定要删除这个视频吗？')) return;

    try {
      await videosApi.deleteVideo(videoId);
      toast({
        title: '成功',
        description: '视频已删除',
      });
      router.push('/community');
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '删除失败',
        variant: 'destructive',
      });
    }
  };

  if (loading) {
    return (
      <main className="relative flex h-screen w-full items-center justify-center overflow-hidden bg-background">
        <p className="font-mono text-sm text-foreground/80">加载中...</p>
      </main>
    );
  }

  if (!video) {
    return (
      <main className="relative flex h-screen w-full items-center justify-center overflow-hidden bg-background">
        <p className="font-mono text-sm text-foreground/80">视频不存在</p>
      </main>
    );
  }

  return (
    <main className="relative min-h-screen w-full overflow-hidden bg-background">
      <CustomCursor />
      <GrainOverlay />

      {/* Shader 背景 */}
      <div
        ref={shaderContainerRef}
        className={`fixed inset-0 z-0 transition-opacity duration-700 ${isLoaded ? "opacity-100" : "opacity-0"}`}
        style={{ contain: "strict" }}
      >
        <Shader className="h-full w-full">
          <Swirl
            colorA="#1275d8"
            colorB="#e19136"
            speed={0.8}
            detail={0.8}
            blend={50}
            coarseX={40}
            coarseY={40}
            mediumX={40}
            mediumY={40}
            fineX={40}
            fineY={40}
          />
          <ChromaFlow
            baseColor="#0066ff"
            upColor="#0066ff"
            downColor="#d1d1d1"
            leftColor="#e19136"
            rightColor="#e19136"
            speed={0.6}
          />
        </Shader>
      </div>

        {/* 内容区域 */}
        <div
          className={`relative z-10 min-h-screen px-4 py-20 transition-opacity duration-700 ${
            isLoaded ? "opacity-100" : "opacity-0"
          }`}
        >
          {/* 顶部导航 */}
          <div className="container mx-auto max-w-6xl mb-6">
            <Link href="/profile">
              <MagneticButton variant="ghost" className="backdrop-blur-md">
                <ArrowLeft className="mr-2 h-4 w-4" />
                返回个人中心
              </MagneticButton>
            </Link>
          </div>

          <div className="container mx-auto max-w-6xl">
            <div className="grid gap-6 lg:grid-cols-3">
              <div className="lg:col-span-2">
                <div className="rounded-lg border border-foreground/10 bg-background/80 backdrop-blur-md overflow-hidden">
                  {(video.oss_url || video.video_url) ? (
                    <div className="relative aspect-video bg-black">
                      <video
                        src={video.oss_url || video.video_url}
                        controls
                        autoPlay
                        loop
                        className="h-full w-full"
                        style={{ maxHeight: '70vh' }}
                        onError={(e) => {
                          const target = e.currentTarget
                          target.style.display = 'none'
                          const parent = target.parentElement
                          if (parent && !parent.querySelector('.video-error-msg')) {
                            const errorDiv = document.createElement('div')
                            errorDiv.className = 'video-error-msg flex aspect-video items-center justify-center bg-black/50'
                            errorDiv.innerHTML = `
                              <div class="text-center">
                                <svg class="mx-auto h-16 w-16 text-foreground/40 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                </svg>
                                <p class="font-mono text-sm text-foreground/60 mb-2">视频加载失败</p>
                                <p class="font-mono text-xs text-foreground/40">视频可能已过期或不存在</p>
                              </div>
                            `
                            parent.appendChild(errorDiv)
                          }
                        }}
                      />
                    </div>
                  ) : (
                    <div className="flex aspect-video items-center justify-center bg-black/50">
                      <p className="font-mono text-sm text-foreground/60">视频加载中...</p>
                    </div>
                  )}
                  <div className="p-6">
                    <div className="mb-4 flex items-start justify-between">
                      <div className="flex-1">
                        <h1 className="font-sans text-2xl font-bold text-foreground">{video.prompt}</h1>
                        <p className="mt-2 font-mono text-xs text-foreground/60">
                          创建于 {new Date(video.created_at).toLocaleString('zh-CN')}
                        </p>
                      </div>
                      {user && user.id === video.user_id && (
                        <button
                          onClick={handleDeleteVideo}
                          className="rounded-lg border border-foreground/20 bg-background/50 p-2 text-red-500 transition-colors hover:bg-red-500/10 hover:text-red-600"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </div>

                    <div className="flex flex-wrap gap-2">
                      <button
                        onClick={handleLike}
                        className={`flex items-center gap-2 rounded-lg border px-4 py-2 font-mono text-sm transition-all ${
                          video.isLiked
                            ? 'border-pink-500 bg-pink-500/20 text-pink-500'
                            : 'border-foreground/20 bg-background/50 text-foreground hover:bg-foreground/10'
                        }`}
                      >
                        <Heart className={`h-4 w-4 ${video.isLiked ? 'fill-current' : ''}`} />
                        {video.likes_count}
                      </button>
                      <button
                        onClick={handleFavorite}
                        className={`flex items-center gap-2 rounded-lg border px-4 py-2 font-mono text-sm transition-all ${
                          video.isFavorited
                            ? 'border-yellow-500 bg-yellow-500/20 text-yellow-500'
                            : 'border-foreground/20 bg-background/50 text-foreground hover:bg-foreground/10'
                        }`}
                      >
                        <Star className={`h-4 w-4 ${video.isFavorited ? 'fill-current' : ''}`} />
                        {video.favorites_count}
                      </button>
                      <button
                        onClick={handleShare}
                        className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-mono text-sm text-foreground transition-colors hover:bg-foreground/10"
                      >
                        <Share2 className="h-4 w-4" />
                        分享
                      </button>
                    </div>

                    {/* 下载按钮 */}
                    {(video.oss_url || video.video_url) && (
                      <div className="mt-4 rounded-lg border border-blue-500/30 bg-blue-500/10 p-4">
                        <div className="mb-3">
                          <label className="mb-1 block font-mono text-xs text-foreground/60">视频链接：</label>
                          <div className="flex gap-2">
                            <input
                              type="text"
                              value={video.oss_url || video.video_url}
                              readOnly
                              className="flex-1 rounded border border-foreground/20 bg-background/50 px-3 py-2 font-mono text-xs text-foreground"
                              onClick={(e) => e.currentTarget.select()}
                            />
                            <button
                              type="button"
                              onClick={async () => {
                                await navigator.clipboard.writeText(video.oss_url || video.video_url!);
                                toast({
                                  title: '成功',
                                  description: '视频链接已复制到剪贴板',
                                });
                              }}
                              className="rounded border border-foreground/20 bg-background/50 px-4 py-2 font-mono text-xs text-foreground transition-colors hover:bg-foreground/10"
                            >
                              复制
                            </button>
                          </div>
                        </div>
                        <button
                          onClick={handleDownloadVideo}
                          className="flex items-center justify-center gap-2 rounded-lg border border-blue-500/50 bg-blue-500/20 px-6 py-3 font-sans text-sm font-semibold text-blue-400 transition-all hover:bg-blue-500/30 hover:scale-105"
                        >
                          <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                          </svg>
                          下载视频到本地
                        </button>
                      </div>
                    )}
                  </div>
                </div>

                <div className="mt-6 rounded-lg border border-foreground/10 bg-background/80 backdrop-blur-md overflow-hidden">
                  <div className="p-6">
                    <h2 className="mb-4 font-sans text-xl font-semibold text-foreground">视频信息</h2>
                    <dl className="grid grid-cols-2 gap-4 font-mono text-sm">
                      <div>
                        <dt className="text-foreground/60">比例</dt>
                        <dd className="font-medium text-foreground">{video.aspect_ratio}</dd>
                      </div>
                      <div>
                        <dt className="text-foreground/60">时长</dt>
                        <dd className="font-medium text-foreground">{video.duration}秒</dd>
                      </div>
                      <div>
                        <dt className="text-foreground/60">清晰度</dt>
                        <dd className="font-medium text-foreground">{video.size === 'small' ? '标清' : '高清'}</dd>
                      </div>
                      <div>
                        <dt className="text-foreground/60">状态</dt>
                        <dd className="font-medium text-foreground">
                          {video.status === 'succeeded' ? '成功' : video.status}
                        </dd>
                      </div>
                    </dl>
                  </div>
                </div>
              </div>

              <div>
                <div className="rounded-lg border border-foreground/10 bg-background/80 backdrop-blur-md overflow-hidden">
                  <div className="p-6">
                    <h2 className="mb-4 flex items-center gap-2 font-sans text-xl font-semibold text-foreground">
                      <MessageCircle className="h-5 w-5" />
                      评论 ({video.comments_count})
                    </h2>

                    {user ? (
                      <form onSubmit={handleSubmitComment} className="mb-6">
                        <textarea
                          placeholder="发表评论..."
                          value={newComment}
                          onChange={(e) => setNewComment(e.target.value)}
                          rows={3}
                          maxLength={500}
                          className="mb-2 w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                        />
                        <div className="flex items-center justify-between">
                          <span className="font-mono text-xs text-foreground/50">
                            {newComment.length}/500
                          </span>
                          <MagneticButton type="submit" size="default" disabled={submitting}>
                            {submitting ? '发送中...' : '发送'}
                          </MagneticButton>
                        </div>
                      </form>
                    ) : (
                      <div className="mb-6 rounded-lg border border-foreground/20 bg-background/50 p-4 text-center">
                        <p className="font-sans text-sm text-foreground">
                          <button
                            onClick={() => router.push('/login')}
                            className="text-blue-400 underline transition-colors hover:text-blue-300"
                          >
                            登录
                          </button>
                          后可以发表评论
                        </p>
                      </div>
                    )}

                    <div className="space-y-4">
                      {comments.length === 0 ? (
                        <p className="text-center font-mono text-sm text-foreground/50">暂无评论</p>
                      ) : (
                        comments.map((comment) => (
                          <div key={comment.id} className="border-b border-foreground/10 pb-4 last:border-0">
                            <div className="mb-1 flex items-start justify-between">
                              <p className="font-sans text-sm font-medium text-foreground">{comment.phone}</p>
                              {user && user.id === comment.user_id && (
                                <button
                                  onClick={() => handleDeleteComment(comment.id)}
                                  className="rounded p-1 text-foreground/50 transition-colors hover:bg-red-500/10 hover:text-red-500"
                                >
                                  <Trash2 className="h-3 w-3" />
                                </button>
                              )}
                            </div>
                            <p className="font-sans text-sm text-foreground">{comment.content}</p>
                            <p className="mt-1 font-mono text-xs text-foreground/50">
                              {new Date(comment.created_at).toLocaleString('zh-CN')}
                            </p>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
    </main>
  );
}

