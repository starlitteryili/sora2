'use client'

import { useState, useEffect } from 'react'
import { AppLayout } from '@/components/app-layout'
import { MagneticButton } from '@/components/magnetic-button'
import { Loader2, Play, Heart, Share2, Eye, Lightbulb, Copy, Check } from 'lucide-react'
import { apiClient } from '@/lib/api/client'
import { useToast } from '@/hooks/use-toast'

export default function InspirationPage() {
  const { toast } = useToast()
  const [posts, setPosts] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedPost, setSelectedPost] = useState<any>(null)
  const [showDialog, setShowDialog] = useState(false)
  const [copiedPrompt, setCopiedPrompt] = useState(false)

  useEffect(() => {
    loadPosts()
  }, [])

  const loadPosts = async () => {
    setLoading(true)
    try {
      const response = await apiClient.get('/api/inspiration/posts')
      setPosts(response.data?.posts || [])
    } catch (error) {
      console.error('加载作品失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const openPostDetail = async (postId: number) => {
    try {
      const response = await apiClient.get(`/api/inspiration/posts/${postId}`)
      setSelectedPost(response)
      setShowDialog(true)
    } catch (error) {
      toast({ title: '错误', description: '加载作品详情失败', variant: 'destructive' })
    }
  }

  const handleShare = async (postId: number) => {
    try {
      await apiClient.post(`/api/inspiration/posts/${postId}/share`)
      toast({ title: '✅ 分享成功' })
    } catch (error) {
      console.error('分享失败:', error)
    }
  }

  const copyPrompt = (prompt: string) => {
    navigator.clipboard.writeText(prompt)
    setCopiedPrompt(true)
    setTimeout(() => setCopiedPrompt(false), 2000)
    toast({ title: '✅ 提示词已复制' })
  }

  return (
    <AppLayout>
      <div className="container mx-auto max-w-7xl px-6 py-12">
        {/* 标题 */}
        <div className="mb-12 space-y-4">
          <div className="inline-block rounded-full border border-foreground/20 bg-foreground/15 px-4 py-1.5 backdrop-blur-md">
            <p className="font-mono text-xs text-foreground/90">灵感广场</p>
          </div>
          <h1 className="font-sans text-6xl font-light tracking-tight text-foreground">
            发现创意灵感
          </h1>
          <p className="max-w-2xl text-lg text-foreground/80">
            探索优秀作品，学习提示词技巧，激发创作灵感
          </p>
        </div>

        {/* 作品列表 */}
        {loading ? (
          <div className="flex justify-center py-24">
            <Loader2 className="h-12 w-12 animate-spin text-[#e19136]" />
          </div>
        ) : posts.length === 0 ? (
          <div className="rounded-2xl border border-foreground/10 bg-background/30 p-24 text-center backdrop-blur-md">
            <Lightbulb className="mx-auto mb-4 h-16 w-16 text-foreground/40" />
            <p className="font-sans text-lg text-foreground/60">暂无作品</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {posts.map(post => (
              <div
                key={post.id}
                className="group cursor-pointer overflow-hidden rounded-2xl border border-foreground/10 bg-background/30 backdrop-blur-md transition-all duration-300 hover:scale-[1.02] hover:border-foreground/20"
                onClick={() => openPostDetail(post.id)}
              >
                <div className="relative aspect-[9/16] overflow-hidden bg-black">
                  {post.video_url ? (
                    <video
                      src={post.video_url}
                      className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                      loop
                      muted
                      playsInline
                      onMouseEnter={(e) => {
                        e.currentTarget.play().catch(() => {
                          // 静默处理播放失败
                          console.warn('Video play failed:', post.id)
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
                  ) : (
                    <div className="flex h-full items-center justify-center bg-foreground/5">
                      <Play className="h-12 w-12 text-foreground/40" />
                    </div>
                  )}
                  
                  {/* 悬浮信息 */}
                  <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100">
                    <div className="absolute bottom-0 left-0 right-0 p-4">
                      <p className="line-clamp-2 font-sans text-sm text-white/90">
                        {post.prompt}
                      </p>
                      <div className="mt-2 flex items-center gap-4 text-xs text-white/70">
                        <div className="flex items-center gap-1">
                          <Eye className="h-3 w-3" />
                          {post.views || 0}
                        </div>
                        <div className="flex items-center gap-1">
                          <Heart className="h-3 w-3" />
                          {post.likes || 0}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="p-4">
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs text-foreground/60">
                      {post.creator}
                    </span>
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        handleShare(post.id)
                      }}
                      className="rounded-lg p-2 text-foreground/60 transition-colors hover:bg-foreground/10 hover:text-foreground"
                    >
                      <Share2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* 详情对话框 */}
        {showDialog && selectedPost && (
          <div
            className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm"
            onClick={() => setShowDialog(false)}
          >
            <div
              className="relative m-6 w-full max-w-4xl rounded-2xl border border-foreground/10 bg-background/90 backdrop-blur-xl"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex flex-col gap-6 p-8 md:flex-row">
                {/* 视频 */}
                <div className="aspect-[9/16] flex-1 overflow-hidden rounded-lg bg-black">
                  {selectedPost.video_url && (
                    <video
                      src={selectedPost.video_url}
                      controls
                      autoPlay
                      loop
                      className="h-full w-full object-cover"
                    />
                  )}
                </div>

                {/* 信息 */}
                <div className="flex flex-1 flex-col">
                  <div className="mb-6">
                    <h2 className="mb-2 font-sans text-2xl font-light text-foreground">
                      作品详情
                    </h2>
                    <p className="font-mono text-xs text-foreground/60">
                      {selectedPost.created_at}
                    </p>
                  </div>

                  <div className="mb-6">
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      提示词
                    </label>
                    <div className="rounded-lg border border-foreground/20 bg-foreground/5 p-4">
                      <p className="mb-3 font-sans text-sm text-foreground">
                        {selectedPost.prompt}
                      </p>
                      <button
                        onClick={() => copyPrompt(selectedPost.prompt)}
                        className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-mono text-xs text-foreground transition-colors hover:bg-background/80"
                      >
                        {copiedPrompt ? (
                          <>
                            <Check className="h-4 w-4" />
                            已复制
                          </>
                        ) : (
                          <>
                            <Copy className="h-4 w-4" />
                            复制提示词
                          </>
                        )}
                      </button>
                    </div>
                  </div>

                  <div className="mt-auto flex gap-3">
                    <button
                      onClick={() => setShowDialog(false)}
                      className="flex-1 rounded-lg border border-foreground/20 bg-background/50 px-6 py-3 font-sans text-sm text-foreground transition-colors hover:bg-background/80"
                    >
                      关闭
                    </button>
                    <div className="flex-1">
                      <MagneticButton
                        size="lg"
                        onClick={() => {
                          copyPrompt(selectedPost.prompt)
                          setShowDialog(false)
                        }}
                        className="w-full"
                      >
                        使用这个提示词
                      </MagneticButton>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}
