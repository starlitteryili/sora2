"use client"

import { Shader, ChromaFlow, Swirl } from "shaders/react"
import { CustomCursor } from "@/components/custom-cursor"
import { GrainOverlay } from "@/components/grain-overlay"
import { MagneticButton } from "@/components/magnetic-button"
import { useRef, useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { videosApi } from "@/lib/api/videos"
import { Video } from "@/lib/types"
import { Heart, MessageCircle, Star, Upload } from "lucide-react"
import { useAuth } from "@/store/AuthContext"
import { useToast } from "@/hooks/use-toast"
import { uploadVideo } from "@/lib/api/upload"

export default function CommunityPage() {
  const router = useRouter()
  const { user } = useAuth()
  const { toast } = useToast()

  const [isLoaded, setIsLoaded] = useState(false)
  const shaderContainerRef = useRef<HTMLDivElement>(null)
  const [videos, setVideos] = useState<Video[]>([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [hasMore, setHasMore] = useState(true)
  const [showUploadModal, setShowUploadModal] = useState(false)
  const [uploadingVideo, setUploadingVideo] = useState(false)
  const [uploadPrompt, setUploadPrompt] = useState('')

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
  }, [])

  useEffect(() => {
    loadVideos(1)
  }, [])

  const loadVideos = async (pageNum: number) => {
    try {
      setLoading(true)
      const response = await videosApi.getVideos(pageNum, 20)
      
      if (response.videos.length < 20) {
        setHasMore(false)
      }

      if (pageNum === 1) {
        setVideos(response.videos)
      } else {
        setVideos((prev) => [...prev, ...response.videos])
      }
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '加载视频失败',
        variant: 'destructive',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleLoadMore = () => {
    const nextPage = page + 1
    setPage(nextPage)
    loadVideos(nextPage)
  }

  const handleLike = async (videoId: number, index: number) => {
    if (!user) {
      router.push('/')
      return
    }

    try {
      const response = await videosApi.toggleLike(videoId)
      setVideos((prev) => {
        const newVideos = [...prev]
        newVideos[index] = {
          ...newVideos[index],
          isLiked: response.isLiked,
          likes_count: newVideos[index].likes_count + (response.isLiked ? 1 : -1),
        }
        return newVideos
      })
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '操作失败',
        variant: 'destructive',
      })
    }
  }

  const handleFavorite = async (videoId: number, index: number) => {
    if (!user) {
      router.push('/')
      return
    }

    try {
      const response = await videosApi.toggleFavorite(videoId)
      setVideos((prev) => {
        const newVideos = [...prev]
        newVideos[index] = {
          ...newVideos[index],
          isFavorited: response.isFavorited,
          favorites_count: newVideos[index].favorites_count + (response.isFavorited ? 1 : -1),
        }
        return newVideos
      })
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '操作失败',
        variant: 'destructive',
      })
    }
  }

  const handleVideoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!user) {
      toast({
        title: '需要登录',
        description: '请先登录后再上传视频',
        variant: 'destructive',
      })
      router.push('/')
      return
    }

    const file = e.target.files?.[0]
    if (!file) return

    // 验证文件类型
    if (!file.type.startsWith('video/')) {
      toast({
        title: '错误',
        description: '请上传视频文件',
        variant: 'destructive',
      })
      return
    }

    // 验证文件大小（限制为100MB）
    if (file.size > 100 * 1024 * 1024) {
      toast({
        title: '错误',
        description: '视频大小不能超过100MB',
        variant: 'destructive',
      })
      return
    }

    if (!uploadPrompt.trim()) {
      toast({
        title: '错误',
        description: '请输入视频描述',
        variant: 'destructive',
      })
      return
    }

    try {
      setUploadingVideo(true)
      
      // 上传视频到OSS/服务器
      toast({
        title: '上传中',
        description: '正在上传视频，请稍候...',
      })
      const videoUrl = await uploadVideo(file)

      // 创建视频记录
      await videosApi.uploadUserVideo(videoUrl, uploadPrompt.trim())

      toast({
        title: '成功',
        description: '视频上传成功！',
      })
      
      setShowUploadModal(false)
      setUploadPrompt('')
      
      // 刷新视频列表
      loadVideos(1)
      setPage(1)
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '视频上传失败',
        variant: 'destructive',
      })
    } finally {
      setUploadingVideo(false)
    }
  }

  return (
    <main className="relative min-h-screen w-full overflow-hidden bg-background">
      <CustomCursor />
      <GrainOverlay />

      {/* Shader背景 */}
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
            intensity={0.9}
            radius={1.8}
            momentum={25}
            maskType="alpha"
            opacity={0.97}
          />
        </Shader>
        <div className="absolute inset-0 bg-black/20" />
      </div>

      {/* 导航栏 */}
      <nav
        className={`fixed left-0 right-0 top-0 z-50 flex items-center justify-between px-6 py-6 transition-opacity duration-700 md:px-12 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        <button
          onClick={() => router.push('/')}
          className="flex items-center gap-2 transition-transform hover:scale-105"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-foreground/15 backdrop-blur-md transition-all duration-300 hover:scale-110 hover:bg-foreground/25">
            <span className="font-sans text-xl font-bold text-foreground">S</span>
          </div>
          <span className="font-sans text-xl font-semibold tracking-tight text-foreground">流光艺境</span>
        </button>

        <div className="hidden items-center gap-6 md:flex">
          <a href="/generate" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            生成视频
          </a>
          <a href="/batch" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            批量生产
          </a>
          <a href="/templates" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            模板库
          </a>
          <a href="/inspiration" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            灵感广场
          </a>
          <span className="font-sans text-sm font-medium text-foreground">
            社区
          </span>
          {user && (
            <a href="/profile" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
              个人中心
            </a>
          )}
        </div>

        <MagneticButton variant="secondary" onClick={() => router.push(user ? '/profile' : '/')}>
          {user ? '个人中心' : '登录'}
        </MagneticButton>
      </nav>

      {/* 主内容 */}
      <div
        className={`relative z-10 px-6 pb-12 pt-32 transition-opacity duration-700 md:px-12 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        <div className="mx-auto max-w-7xl">
          <div className="mb-12 flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
            <div>
              <h1 className="mb-2 font-sans text-5xl font-light text-foreground md:text-6xl lg:text-7xl">
                视频社区
              </h1>
              <p className="font-mono text-sm text-foreground/60 md:text-base">
                / 探索其他用户创作的精彩视频
              </p>
            </div>
            {user && (
              <button
                onClick={() => setShowUploadModal(true)}
                className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-6 py-3 font-sans text-sm font-medium text-foreground backdrop-blur-md transition-colors hover:bg-foreground/10"
              >
                <Upload className="h-5 w-5" />
                上传视频
              </button>
            )}
          </div>

          {loading && videos.length === 0 ? (
            <div className="py-12 text-center">
              <p className="font-mono text-sm text-foreground/80">加载中...</p>
            </div>
          ) : videos.length === 0 ? (
            <div className="py-12 text-center">
              <p className="font-mono text-sm text-foreground/60">暂无视频</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                {videos.map((video, index) => (
                  <div
                    key={video.id}
                    className="group overflow-hidden rounded-lg border border-foreground/10 bg-background/30 backdrop-blur-sm transition-all hover:border-foreground/30 hover:shadow-lg"
                  >
                    <div
                      className="cursor-pointer"
                      onClick={() => router.push(`/video/${video.id}`)}
                    >
                      {video.oss_url && (
                        <div className="relative aspect-[9/16] overflow-hidden bg-black/50">
                          <video
                            src={video.oss_url}
                            className="h-full w-full object-cover"
                            muted
                            loop
                            playsInline
                            onMouseEnter={(e) => {
                              e.currentTarget.play().catch(() => {
                                // 静默处理播放失败
                                console.warn('Video play failed:', video.id)
                              })
                            }}
                            onMouseLeave={(e) => {
                              try {
                                e.currentTarget.pause()
                                e.currentTarget.currentTime = 0
                              } catch (error) {
                                // 静默处理暂停失败
                              }
                            }}
                            onError={(e) => {
                              const target = e.currentTarget
                              target.style.display = 'none'
                            }}
                          />
                        </div>
                      )}
                    </div>
                    <div className="p-4">
                      <p
                        className="mb-3 line-clamp-2 cursor-pointer text-sm text-foreground/90"
                        onClick={() => router.push(`/video/${video.id}`)}
                      >
                        {video.prompt}
                      </p>
                      <div className="flex items-center gap-4 text-xs text-foreground/60">
                        <button
                          className="flex items-center gap-1 transition-colors hover:text-red-500"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleLike(video.id, index)
                          }}
                        >
                          <Heart
                            className={`h-3 w-3 ${video.isLiked ? 'fill-red-500 text-red-500' : ''}`}
                          />
                          <span>{video.likes_count}</span>
                        </button>
                        <button
                          className="flex items-center gap-1 transition-colors hover:text-yellow-500"
                          onClick={(e) => {
                            e.stopPropagation()
                            handleFavorite(video.id, index)
                          }}
                        >
                          <Star
                            className={`h-3 w-3 ${video.isFavorited ? 'fill-yellow-500 text-yellow-500' : ''}`}
                          />
                          <span>{video.favorites_count}</span>
                        </button>
                        <div className="flex items-center gap-1">
                          <MessageCircle className="h-3 w-3" />
                          <span>{video.comments_count}</span>
                        </div>
                      </div>
                      <p className="mt-2 font-mono text-xs text-foreground/50">
                        {new Date(video.created_at).toLocaleDateString('zh-CN')}
                      </p>
                    </div>
                  </div>
                ))}
              </div>

              {hasMore && (
                <div className="mt-8 text-center">
                  {loading ? (
                    <p className="font-mono text-sm text-foreground/60">加载中...</p>
                  ) : (
                    <MagneticButton onClick={handleLoadMore} variant="secondary">
                      加载更多
                    </MagneticButton>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* 上传视频模态框 */}
      {showUploadModal && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-2xl border border-foreground/20 bg-background/95 p-8 shadow-2xl backdrop-blur-md">
            <div className="mb-6 flex items-center justify-between">
              <h2 className="font-sans text-2xl font-light text-foreground">上传视频</h2>
              <button
                onClick={() => {
                  setShowUploadModal(false)
                  setUploadPrompt('')
                }}
                className="rounded-full p-2 transition-colors hover:bg-foreground/10"
                disabled={uploadingVideo}
              >
                <svg className="h-6 w-6 text-foreground" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="space-y-4">
              {/* 视频描述 */}
              <div>
                <label className="mb-2 block font-mono text-xs text-foreground/80">
                  视频描述 *
                </label>
                <textarea
                  value={uploadPrompt}
                  onChange={(e) => setUploadPrompt(e.target.value)}
                  placeholder="描述您的视频内容..."
                  rows={3}
                  maxLength={500}
                  disabled={uploadingVideo}
                  className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none disabled:opacity-50"
                />
                <p className="mt-1 text-right font-mono text-xs text-foreground/50">
                  {uploadPrompt.length}/500
                </p>
              </div>

              {/* 文件上传 */}
              <div>
                <label className="mb-2 block font-mono text-xs text-foreground/80">
                  选择视频文件 *
                </label>
                <label className="block w-full cursor-pointer rounded-lg border-2 border-dashed border-foreground/20 bg-background/50 px-4 py-8 text-center transition-colors hover:border-foreground/40 hover:bg-background/70">
                  <input
                    type="file"
                    accept="video/*"
                    onChange={handleVideoUpload}
                    disabled={uploadingVideo}
                    className="hidden"
                  />
                  <div className="flex flex-col items-center gap-2">
                    <Upload className="h-12 w-12 text-foreground/40" />
                    <span className="font-sans text-sm text-foreground/60">
                      {uploadingVideo ? '上传中...' : '点击选择视频文件'}
                    </span>
                    <span className="font-mono text-xs text-foreground/40">
                      支持 MP4、MOV、AVI 格式，最大100MB
                    </span>
                  </div>
                </label>
              </div>

              {/* 提示 */}
              <div className="rounded-lg border border-foreground/10 bg-foreground/5 p-3">
                <p className="font-mono text-xs text-foreground/60">
                  提示：请确保上传的视频内容符合社区规范
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </main>
  )
}
