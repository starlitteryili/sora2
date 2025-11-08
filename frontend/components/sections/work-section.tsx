"use client"

import { useReveal } from "@/hooks/use-reveal"
import { useState, useEffect } from "react"
import { videosApi } from "@/lib/api/videos"
import { Video } from "@/lib/types"
import { Heart, Star, MessageCircle } from "lucide-react"
import { useRouter } from "next/navigation"

export function WorkSection() {
  const { ref, isVisible } = useReveal(0.3)
  const router = useRouter()
  const [videos, setVideos] = useState<Video[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadVideos()
  }, [])

  const loadVideos = async () => {
    try {
      // 只获取最新的3个视频
      const response = await videosApi.getVideos(1, 3)
      setVideos(response.videos)
    } catch (error) {
      console.error('Failed to load videos:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section
      ref={ref}
      className="flex h-screen w-screen shrink-0 snap-start items-center px-6 pt-20 md:px-12 md:pt-0 lg:px-16"
    >
      <div className="mx-auto w-full max-w-7xl">
        <div
          className={`mb-12 transition-all duration-700 md:mb-16 ${
            isVisible ? "translate-x-0 opacity-100" : "-translate-x-12 opacity-0"
          }`}
        >
          <h2 className="mb-2 font-sans text-5xl font-light tracking-tight text-foreground md:text-6xl lg:text-7xl">
            社区作品
          </h2>
          <p className="font-mono text-sm text-foreground/60 md:text-base">/ 最新AI视频创作</p>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-12">
            <p className="font-mono text-sm text-foreground/60">加载中...</p>
          </div>
        ) : videos.length === 0 ? (
          <div className="flex items-center justify-center py-12">
            <p className="font-mono text-sm text-foreground/60">暂无视频</p>
          </div>
        ) : (
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {videos.map((video, i) => (
              <VideoCard key={video.id} video={video} index={i} isVisible={isVisible} onClick={() => router.push(`/video/${video.id}`)} />
            ))}
          </div>
        )}
      </div>
    </section>
  )
}

function VideoCard({
  video,
  index,
  isVisible,
  onClick,
}: {
  video: Video
  index: number
  isVisible: boolean
  onClick: () => void
}) {
  const getRevealClass = () => {
    if (!isVisible) {
      return "translate-y-16 opacity-0"
    }
    return "translate-y-0 opacity-100"
  }

  return (
    <div
      className={`group cursor-pointer transition-all duration-700 ${getRevealClass()}`}
      style={{
        transitionDelay: `${index * 100}ms`,
      }}
      onClick={onClick}
    >
      <div className="overflow-hidden rounded-lg border border-foreground/10 bg-background/30 backdrop-blur-sm transition-all duration-300 hover:border-foreground/30 hover:shadow-lg">
        {video.oss_url && (
          <div className="relative aspect-[9/16] overflow-hidden bg-black/50">
            <video
              src={video.oss_url}
              className="h-full w-full object-cover"
              muted
              loop
              playsInline
              onMouseEnter={(e) => e.currentTarget.play()}
              onMouseLeave={(e) => {
                e.currentTarget.pause()
                e.currentTarget.currentTime = 0
              }}
            />
          </div>
        )}
        <div className="p-4">
          <p className="mb-3 line-clamp-2 text-sm text-foreground/90">
            {video.prompt}
          </p>
          <div className="flex items-center gap-4 text-xs text-foreground/60">
            <div className="flex items-center gap-1">
              <Heart className="h-3 w-3" />
              <span>{video.likes_count}</span>
            </div>
            <div className="flex items-center gap-1">
              <Star className="h-3 w-3" />
              <span>{video.favorites_count}</span>
            </div>
            <div className="flex items-center gap-1">
              <MessageCircle className="h-3 w-3" />
              <span>{video.comments_count}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
