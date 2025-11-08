"use client"

import { AppLayout } from "@/components/app-layout"
import { MagneticButton } from "@/components/magnetic-button"
import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { useAuth } from "@/store/AuthContext"
import { userApi } from "@/lib/api/user"
import { videosApi } from "@/lib/api/videos"
import { Video } from "@/lib/types"
import { Heart, MessageCircle, Star, CheckCircle, Sparkles } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

export default function ProfilePage() {
  const router = useRouter()
  const { user, loading: authLoading, logout } = useAuth()
  const { toast } = useToast()

  const [activeTab, setActiveTab] = useState<'videos' | 'favorites' | 'tasks' | 'settings'>('videos')
  const [myVideos, setMyVideos] = useState<Video[]>([])
  const [favorites, setFavorites] = useState<Video[]>([])
  const [tasks, setTasks] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedVideos, setSelectedVideos] = useState<Set<number>>(new Set())
  const [publishing, setPublishing] = useState(false)
  
  // 密码设置
  const [oldPassword, setOldPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmNewPassword, setConfirmNewPassword] = useState('')
  const [changingPassword, setChangingPassword] = useState(false)

  // 确保每次进入页面都重置选择状态
  useEffect(() => {
    setSelectedVideos(new Set())
  }, [])

  // 切换标签时重置选择状态
  useEffect(() => {
    setSelectedVideos(new Set())
  }, [activeTab])

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/login')
      return
    }

    if (user) {
      loadData()
    }
  }, [user, authLoading, router])

  const loadData = async () => {
    try {
      setLoading(true)
      const [videosResponse, favoritesResponse] = await Promise.all([
        userApi.getUserVideos(1, 50),
        userApi.getUserFavorites(1, 50),
      ])
      setMyVideos(videosResponse.videos)
      setFavorites(favoritesResponse.videos)
      
      // 任务列表显示所有视频（按创建时间倒序）
      // 包括生成中、成功、失败的视频
      const allVideos = videosResponse.videos.map((v: any) => ({
        id: v.id,
        type: v.aspect_ratio === '9:16' ? '竖屏视频' : '横屏视频',
        status: v.status === 'succeeded' ? 'completed' : 
                v.status === 'failed' ? 'failed' : 
                v.status === 'running' ? 'processing' : 'pending',
        progress: v.progress || 0,
        created_at: v.created_at,
        prompt: v.prompt,
        video_url: v.oss_url || v.video_url,
      }))
      setTasks(allVideos)
    } catch (error) {
      console.error('加载数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = async () => {
    await logout()
    toast({
      title: '已退出登录',
      description: '期待您再次回来',
    })
    router.push('/')
  }

  const toggleSelectVideo = (videoId: number) => {
    setSelectedVideos((prev) => {
      const newSet = new Set(prev)
      if (newSet.has(videoId)) {
        newSet.delete(videoId)
      } else {
        newSet.add(videoId)
      }
      return newSet
    })
  }

  const handlePublishToCommunity = async () => {
    if (selectedVideos.size === 0) return

    setPublishing(true)
    try {
      const videoIds = Array.from(selectedVideos)
      await videosApi.publishToCommunity(videoIds)
      
      toast({
        title: '发布成功',
        description: `已成功发布 ${videoIds.length} 个视频到社区`,
      })
      
      setSelectedVideos(new Set())
      await loadData()
    } catch (error: any) {
      toast({
        title: '发布失败',
        description: error.message || '发布视频失败',
        variant: 'destructive',
      })
    } finally {
      setPublishing(false)
    }
  }

  const handlePublishSelected = async () => {
    if (selectedVideos.size === 0) {
      toast({
        title: '提示',
        description: '请至少选择一个视频',
        variant: 'default',
      })
      return
    }

    await handlePublishToCommunity()
  }

  const handleChangePassword = async () => {
    if (!newPassword || !confirmNewPassword) {
      toast({
        title: '错误',
        description: '请填写新密码',
        variant: 'destructive',
      })
      return
    }

    if (newPassword.length < 6) {
      toast({
        title: '错误',
        description: '密码至少6个字符',
        variant: 'destructive',
      })
      return
    }

    if (newPassword !== confirmNewPassword) {
      toast({
        title: '错误',
        description: '两次密码输入不一致',
        variant: 'destructive',
      })
      return
    }

    setChangingPassword(true)
    try {
      await userApi.changePassword({
        oldPassword: oldPassword || undefined,
        newPassword,
      })
      
      toast({
        title: '成功',
        description: '密码修改成功',
      })
      
      setOldPassword('')
      setNewPassword('')
      setConfirmNewPassword('')
    } catch (error: any) {
      toast({
        title: '失败',
        description: error.message || '修改密码失败',
        variant: 'destructive',
      })
    } finally {
      setChangingPassword(false)
    }
  }

  const renderSettings = () => {
    return (
      <div className="mx-auto max-w-2xl">
        <div className="rounded-2xl border border-foreground/10 bg-background/30 p-8 backdrop-blur-md">
          <h2 className="mb-6 font-sans text-2xl font-light text-foreground">修改密码</h2>
          
          <div className="space-y-6">
            <div>
              <label className="mb-2 block font-mono text-xs text-foreground/80">
                旧密码（如果未设置过密码可留空）
              </label>
              <input
                type="password"
                value={oldPassword}
                onChange={(e) => setOldPassword(e.target.value)}
                placeholder="请输入旧密码"
                className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-2 block font-mono text-xs text-foreground/80">
                新密码
              </label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="至少6个字符"
                minLength={6}
                className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-2 block font-mono text-xs text-foreground/80">
                确认新密码
              </label>
              <input
                type="password"
                value={confirmNewPassword}
                onChange={(e) => setConfirmNewPassword(e.target.value)}
                placeholder="请再次输入新密码"
                minLength={6}
                className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
              />
            </div>

            <MagneticButton
              onClick={handleChangePassword}
              disabled={changingPassword}
              size="lg"
              className="w-full"
            >
              {changingPassword ? '修改中...' : '修改密码'}
            </MagneticButton>

            <div className="rounded-lg border border-foreground/10 bg-foreground/5 p-4">
              <p className="mb-2 font-mono text-xs font-medium text-foreground/80">提示：</p>
              <ul className="space-y-1 font-mono text-xs text-foreground/60">
                <li>• 密码至少6个字符</li>
                <li>• 如果您之前通过验证码登录，首次设置密码时旧密码可留空</li>
                <li>• 修改密码后需要重新登录</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    )
  }

  const renderTasksList = () => {
    if (tasks.length === 0) {
      return (
        <div className="rounded-2xl border border-foreground/10 bg-background/30 p-24 text-center backdrop-blur-md">
          <Sparkles className="mx-auto mb-4 h-16 w-16 text-foreground/40" />
          <p className="font-sans text-lg text-foreground/60">暂无任务</p>
          <p className="mt-2 font-mono text-sm text-foreground/40">前往批量生产创建任务</p>
        </div>
      )
    }

    return (
      <div className="rounded-2xl border border-foreground/10 bg-background/30 backdrop-blur-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-foreground/10 bg-foreground/5">
                <th className="p-4 text-left font-mono text-xs text-foreground/80">任务ID</th>
                <th className="p-4 text-left font-mono text-xs text-foreground/80">视频类型</th>
                <th className="p-4 text-left font-mono text-xs text-foreground/80">状态</th>
                <th className="p-4 text-left font-mono text-xs text-foreground/80">进度</th>
                <th className="p-4 text-left font-mono text-xs text-foreground/80">创建时间</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((task) => (
                <tr key={task.id} className="border-b border-foreground/5">
                  <td className="p-4 font-mono text-sm text-foreground">{task.id}</td>
                  <td className="p-4 font-sans text-sm text-foreground">{task.type}</td>
                  <td className="p-4">
                    <span className={`inline-block rounded-full px-3 py-1 font-mono text-xs ${
                      task.status === 'completed' ? 'bg-green-500/10 text-green-500' :
                      task.status === 'processing' ? 'bg-blue-500/10 text-blue-500' :
                      task.status === 'failed' ? 'bg-red-500/10 text-red-500' :
                      'bg-yellow-500/10 text-yellow-500'
                    }`}>
                      {task.status === 'completed' ? '已完成' :
                       task.status === 'processing' ? '处理中' :
                       task.status === 'failed' ? '失败' : '等待中'}
                    </span>
                  </td>
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <div className="h-2 w-24 overflow-hidden rounded-full bg-foreground/10">
                        <div
                          className="h-full rounded-full bg-[#e19136] transition-all"
                          style={{ width: `${task.progress || 0}%` }}
                        />
                      </div>
                      <span className="font-mono text-xs text-foreground/60">{task.progress || 0}%</span>
                    </div>
                  </td>
                  <td className="p-4 font-mono text-xs text-foreground/60">
                    {new Date(task.created_at).toLocaleString('zh-CN')}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    )
  }

  const renderVideoGrid = (videos: Video[]) => {
    if (videos.length === 0) {
      return (
        <div className="rounded-2xl border border-foreground/10 bg-background/30 p-24 text-center backdrop-blur-md">
          <Sparkles className="mx-auto mb-4 h-16 w-16 text-foreground/40" />
          <p className="font-sans text-lg text-foreground/60">暂无内容</p>
        </div>
      )
    }

    const isMyVideosTab = activeTab === 'videos'

    return (
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {videos.map((video) => {
          const isSelected = selectedVideos.has(video.id)
          return (
            <div
              key={video.id}
              className="group relative cursor-pointer overflow-hidden rounded-2xl border border-foreground/10 bg-background/30 backdrop-blur-md transition-all duration-300 hover:scale-[1.02] hover:border-foreground/20"
              onClick={() => {
                const hasSelection = selectedVideos.size > 0
                if (isMyVideosTab && hasSelection) {
                  toggleSelectVideo(video.id)
                } else {
                  router.push(`/video/${video.id}`)
                }
              }}
            >
              {(video.oss_url || video.video_url) ? (
                <div className="relative aspect-[9/16] overflow-hidden bg-black">
                  <video
                    src={video.oss_url || video.video_url}
                    className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                    muted
                    loop
                    playsInline
                    onMouseEnter={(e) => {
                      e.currentTarget.play().catch(() => {
                        // 静默处理播放失败（例如404、CORS等）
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
                      // 视频加载失败时显示占位符
                      const target = e.currentTarget
                      target.style.display = 'none'
                      const parent = target.parentElement
                      if (parent && !parent.querySelector('.video-error-placeholder')) {
                        const placeholder = document.createElement('div')
                        placeholder.className = 'video-error-placeholder absolute inset-0 flex flex-col items-center justify-center bg-foreground/5'
                        placeholder.innerHTML = `
                          <svg class="h-12 w-12 text-foreground/40 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                          </svg>
                          <p class="font-mono text-xs text-foreground/60">视频已过期</p>
                          <p class="font-mono text-xs text-foreground/40 mt-1">请重新生成</p>
                        `
                        parent.appendChild(placeholder)
                      }
                    }}
                  />
                  {isMyVideosTab && selectedVideos.size > 0 && (
                    <div className="absolute right-3 top-3 z-10">
                      <div className={`flex h-7 w-7 items-center justify-center rounded-full transition-all ${
                        isSelected 
                          ? 'bg-[#e19136] text-white shadow-lg' 
                          : 'border border-white/60 bg-white/20 text-white backdrop-blur-sm'
                      }`}>
                        {isSelected && <CheckCircle className="h-5 w-5" />}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="relative aspect-[9/16] flex items-center justify-center overflow-hidden bg-foreground/5">
                  <p className="font-mono text-xs text-foreground/60">处理中...</p>
                </div>
              )}
              
              <div className="p-5">
                <p className="mb-3 line-clamp-2 font-sans text-sm text-foreground/90">
                  {video.prompt}
                </p>
                <div className="flex items-center gap-4 text-xs text-foreground/60">
                  <div className="flex items-center gap-1">
                    <Heart className="h-3 w-3" />
                    <span>{video.likes_count || 0}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <Star className="h-3 w-3" />
                    <span>{video.favorites_count || 0}</span>
                  </div>
                  <div className="flex items-center gap-1">
                    <MessageCircle className="h-3 w-3" />
                    <span>{video.comments_count || 0}</span>
                  </div>
                </div>
                <p className="mt-2 font-mono text-xs text-foreground/50">
                  {new Date(video.created_at).toLocaleDateString('zh-CN')}
                </p>
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  if (authLoading || loading) {
    return (
      <AppLayout showNav={false}>
        <div className="flex min-h-screen items-center justify-center">
          <p className="font-mono text-sm text-foreground/80">加载中...</p>
        </div>
      </AppLayout>
    )
  }

  return (
    <AppLayout>
      <div className="container mx-auto max-w-7xl px-4 py-6 sm:px-6 sm:py-12">
        {/* 头部信息 */}
        <div className="mb-8 sm:mb-12 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="mb-3 sm:mb-4 inline-block rounded-full border border-foreground/20 bg-foreground/15 px-3 py-1 sm:px-4 sm:py-1.5 backdrop-blur-md">
              <p className="font-mono text-[10px] sm:text-xs text-foreground/90">个人中心</p>
            </div>
            <h1 className="mb-2 font-sans text-4xl sm:text-5xl md:text-6xl font-light tracking-tight text-foreground">
              我的作品
            </h1>
            <p className="font-mono text-xs sm:text-sm text-foreground/60">
              {user?.email || user?.phone}
            </p>
          </div>
          
          <MagneticButton variant="secondary" onClick={handleLogout} className="self-start sm:self-auto">
            退出登录
          </MagneticButton>
        </div>

        {/* Tab切换和操作按钮 */}
        <div className="mb-8 flex items-center justify-between rounded-2xl border border-foreground/10 bg-background/30 p-6 backdrop-blur-md">
          <div className="flex gap-6">
            <button
              onClick={() => setActiveTab('videos')}
              className={`group relative pb-1 font-sans text-sm font-medium transition-colors ${
                activeTab === 'videos' ? 'text-foreground' : 'text-foreground/60 hover:text-foreground/80'
              }`}
            >
              我的视频 ({myVideos.length})
              <span
                className={`absolute bottom-0 left-0 h-px bg-[#e19136] transition-all duration-300 ${
                  activeTab === 'videos' ? 'w-full' : 'w-0 group-hover:w-full'
                }`}
              />
            </button>
            <button
              onClick={() => setActiveTab('favorites')}
              className={`group relative pb-1 font-sans text-sm font-medium transition-colors ${
                activeTab === 'favorites' ? 'text-foreground' : 'text-foreground/60 hover:text-foreground/80'
              }`}
            >
              我的收藏 ({favorites.length})
              <span
                className={`absolute bottom-0 left-0 h-px bg-[#e19136] transition-all duration-300 ${
                  activeTab === 'favorites' ? 'w-full' : 'w-0 group-hover:w-full'
                }`}
              />
            </button>
            <button
              onClick={() => setActiveTab('tasks')}
              className={`group relative pb-1 font-sans text-sm font-medium transition-colors ${
                activeTab === 'tasks' ? 'text-foreground' : 'text-foreground/60 hover:text-foreground/80'
              }`}
            >
              任务列表 ({tasks.length})
              <span
                className={`absolute bottom-0 left-0 h-px bg-[#e19136] transition-all duration-300 ${
                  activeTab === 'tasks' ? 'w-full' : 'w-0 group-hover:w-full'
                }`}
              />
            </button>
            <button
              onClick={() => setActiveTab('settings')}
              className={`group relative pb-1 font-sans text-sm font-medium transition-colors ${
                activeTab === 'settings' ? 'text-foreground' : 'text-foreground/60 hover:text-foreground/80'
              }`}
            >
              设置
              <span
                className={`absolute bottom-0 left-0 h-px bg-[#e19136] transition-all duration-300 ${
                  activeTab === 'settings' ? 'w-full' : 'w-0 group-hover:w-full'
                }`}
              />
            </button>
          </div>
          
          {/* 批量操作按钮 */}
          {activeTab === 'videos' && myVideos.length > 0 && (
            <div className="flex gap-3">
              {selectedVideos.size === 0 ? (
                <button
                  onClick={() => {
                    const allVideoIds = new Set(myVideos.map(v => v.id))
                    setSelectedVideos(allVideoIds)
                  }}
                  className="rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground transition-colors hover:bg-background/80"
                >
                  选择视频
                </button>
              ) : (
                <>
                  <button
                    onClick={() => setSelectedVideos(new Set())}
                    className="rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground transition-colors hover:bg-background/80"
                  >
                    取消选择
                  </button>
                  <MagneticButton 
                    onClick={handlePublishSelected}
                    disabled={publishing}
                  >
                    {publishing ? '发布中...' : `上传到社区 (${selectedVideos.size})`}
                  </MagneticButton>
                </>
              )}
            </div>
          )}
        </div>

        {/* 内容展示 */}
        {activeTab === 'videos' && renderVideoGrid(myVideos)}
        {activeTab === 'favorites' && renderVideoGrid(favorites)}
        {activeTab === 'tasks' && renderTasksList()}
        {activeTab === 'settings' && renderSettings()}
      </div>
    </AppLayout>
  )
}
