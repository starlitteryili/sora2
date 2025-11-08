"use client"

import { Shader, ChromaFlow, Swirl } from "shaders/react"
import { CustomCursor } from "@/components/custom-cursor"
import { GrainOverlay } from "@/components/grain-overlay"
import { MagneticButton } from "@/components/magnetic-button"
import { useRef, useEffect, useState } from "react"
import { useAuth } from "@/store/AuthContext"
import { useRouter } from "next/navigation"
import { videosApi } from "@/lib/api/videos"
import { SoraProgress } from "@/lib/types"
import { useToast } from "@/hooks/use-toast"
import { uploadImage } from "@/lib/api/upload"
import { optimizePrompt } from "@/lib/api/ai"
import Link from "next/link"
import { Sparkles, Coins } from "lucide-react"
import { creditsApi } from "@/lib/api/credits"

export default function GeneratePage() {
  const router = useRouter()
  const { user, loading: authLoading } = useAuth()
  const { toast } = useToast()
  
  const [isLoaded, setIsLoaded] = useState(false)
  const shaderContainerRef = useRef<HTMLDivElement>(null)

  const [prompt, setPrompt] = useState('')
  const [originalPrompt, setOriginalPrompt] = useState('')  // 保存原始提示词
  const [optimizedPrompt, setOptimizedPrompt] = useState<{english: string; chinese: string} | null>(null)  // 保存优化后的提示词
  const [useOptimized, setUseOptimized] = useState(false)  // 是否使用优化后的提示词
  const [imageUrl, setImageUrl] = useState('')
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [uploadingImage, setUploadingImage] = useState(false)
  const [aspectRatio, setAspectRatio] = useState('9:16')
  const [duration, setDuration] = useState(10)
  const [size, setSize] = useState('small')
  const [enableSuperResolve, setEnableSuperResolve] = useState(false) // 是否启用超分辨（超清4K）
  const [generating, setGenerating] = useState(false)
  const [progress, setProgress] = useState<SoraProgress | null>(null)
  const [generatedVideoUrl, setGeneratedVideoUrl] = useState<string | null>(null)
  const [videoId, setVideoId] = useState<string | null>(null)
  const [optimizing, setOptimizing] = useState(false)
  const [balance, setBalance] = useState<number>(0)

  useEffect(() => {
    if (user) {
      creditsApi.getBalance().then(({ balance }) => setBalance(balance)).catch(console.error)
    }
  }, [user])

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

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // 验证文件类型
    if (!file.type.startsWith('image/')) {
      toast({
        title: '错误',
        description: '请上传图片文件',
        variant: 'destructive',
      })
      return
    }

    // 验证文件大小（限制为10MB）
    if (file.size > 10 * 1024 * 1024) {
      toast({
        title: '错误',
        description: '图片大小不能超过10MB',
        variant: 'destructive',
      })
      return
    }

    try {
      setUploadingImage(true)
      setImageFile(file)
      const url = await uploadImage(file)
      setImageUrl(url)
      toast({
        title: '成功',
        description: '图片上传成功',
      })
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '图片上传失败',
        variant: 'destructive',
      })
      setImageFile(null)
      setImageUrl('')
    } finally {
      setUploadingImage(false)
    }
  }

  const handleRemoveImage = () => {
    setImageFile(null)
    setImageUrl('')
  }

  const handleOptimizePrompt = async () => {
    if (!prompt.trim()) {
      toast({
        title: '提示',
        description: '请先输入提示词',
        variant: 'destructive',
      })
      return
    }

    try {
      setOptimizing(true)
      console.log('🤖 开始Qwen优化提示词...')
      console.log('📝 原始提示词:', prompt)
      console.log('🖼️ 图片URL:', imageUrl || '无')
      
      toast({
        title: 'Qwen AI优化中',
        description: '正在使用Qwen多模态模型生成专业提示词...',
      })

      const result = await optimizePrompt(
        prompt, 
        imageUrl || undefined,
        undefined,  // videoType
        duration,
        aspectRatio
      )
      
      console.log('✅ Qwen优化成功:', result)
      
      // 保存原始和优化后的提示词
      setOriginalPrompt(prompt)
      setOptimizedPrompt({
        english: result.english,
        chinese: result.chinese
      })
      
      // 自动切换到优化后的中文版本（用户可见）
      setPrompt(result.chinese)
      setUseOptimized(true)
      
      toast({
        title: '优化成功',
        description: 'Qwen已生成专业电影级提示词！您可以随时切换回原版',
      })
    } catch (error: any) {
      console.error('❌ Qwen优化失败:', error)
      toast({
        title: '优化失败',
        description: error.message || 'AI优化服务暂时不可用，请稍后重试',
        variant: 'destructive',
      })
    } finally {
      setOptimizing(false)
    }
  }

  // 切换使用原始或优化后的提示词
  const togglePromptVersion = () => {
    if (!optimizedPrompt) return
    
    if (useOptimized) {
      setPrompt(originalPrompt)
      setUseOptimized(false)
      toast({
        title: '已切换',
        description: '使用原始提示词',
      })
    } else {
      setPrompt(optimizedPrompt.chinese)
      setUseOptimized(true)
      toast({
        title: '已切换',
        description: '使用Qwen优化后的提示词',
      })
    }
  }

  const handleDownloadVideo = async () => {
    if (!generatedVideoUrl) return;

    toast({
      title: '开始下载',
      description: '正在准备下载视频，请稍候...',
    });

    // 方法1: 尝试使用阿里云 OSS 的下载参数
    try {
      const ossUrl = new URL(generatedVideoUrl);
      ossUrl.searchParams.set('response-content-disposition', `attachment; filename="sora-video-${videoId || Date.now()}.mp4"`);
      
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = ossUrl.toString();
      a.download = `sora-video-${videoId || Date.now()}.mp4`;
      
      document.body.appendChild(a);
      a.click();
      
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
      const proxyUrl = `${process.env.NEXT_PUBLIC_API_URL}/api/download/proxy?url=${encodeURIComponent(generatedVideoUrl)}`;
      
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = proxyUrl;
      a.download = `sora-video-${videoId || Date.now()}.mp4`;
      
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

    // 方法3: 直接打开链接
    try {
      window.open(generatedVideoUrl, '_blank');
      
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

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!user) {
      toast({
        title: '需要登录',
        description: '请先登录后再生成视频',
        variant: 'destructive',
      })
      router.push('/')
      return
    }

    if (!prompt.trim()) {
      toast({
        title: '错误',
        description: '请输入提示词',
        variant: 'destructive',
      })
      return
    }

    let lastProgress = null as SoraProgress | null

    try {
      setGenerating(true)
      setProgress(null)
      setGeneratedVideoUrl(null)
      setVideoId(null)

      // 如果使用优化后的提示词，发送英文版本给Sora
      const finalPrompt = (useOptimized && optimizedPrompt) 
        ? optimizedPrompt.english 
        : prompt.trim()

      await videosApi.generateVideo(
        {
          prompt: finalPrompt,
          url: imageUrl.trim() || undefined,
          aspectRatio,
          duration,
          size,
          enableSuperResolve, // 传递超清选项
        },
        (progressData) => {
          console.log(`🎬 页面更新进度:`, progressData);
          lastProgress = progressData as SoraProgress // 保存最后一次进度
          setProgress(progressData)

          if (progressData.status === 'succeeded') {
            const videoUrl = progressData.ossUrl || progressData.results?.[0]?.url
            console.log(`✅ 视频生成成功!`);
            console.log(`  - OSS URL:`, progressData.ossUrl);
            console.log(`  - Results:`, progressData.results);
            console.log(`  - 最终 URL:`, videoUrl);
            console.log(`  - Video ID:`, progressData.videoId);
            
            setGeneratedVideoUrl(videoUrl || null)
            setVideoId(progressData.videoId ? String(progressData.videoId) : null)
            
            toast({
              title: '成功',
              description: `视频生成成功！${videoUrl ? '' : ' (URL 缺失)'}`,
            })
          } else if (progressData.status === 'failed') {
            console.log(`❌ 视频生成失败:`, progressData.error);
            console.log(`   失败原因:`, progressData.failure_reason);
            
            // 特别处理输入违规错误
            let errorTitle = '生成失败';
            let errorDescription = progressData.error || '视频生成失败';
            
            if (progressData.failure_reason === 'input_moderation' || 
                errorDescription.includes('输入内容违规') ||
                errorDescription.includes('真人照片')) {
              errorTitle = '⚠️ 输入违规';
              errorDescription = '可能包含真人照片或敏感内容！\n请勿上传真人照片，使用虚拟角色、卡通人物或风景图片。';
            }
            
            toast({
              title: errorTitle,
              description: errorDescription,
              variant: 'destructive',
              duration: 10000, // 显示10秒，让用户有足够时间阅读
            })
          }
        }
      )
    } catch (error: any) {
      // 检查最后的进度状态，如果已经成功就不显示错误
      if (lastProgress) {
        if (lastProgress.status === 'succeeded') {
          console.log('✅ 视频生成成功，忽略连接关闭错误')
        } else if (lastProgress.status === 'failed') {
          // 失败消息已经在进度回调中显示了
          console.log('❌ 视频生成失败:', lastProgress.error || '未知错误')
        } else {
          // 生成中断
          console.error('❌ 视频生成中断:', error)
          toast({
            title: '网络错误',
            description: '连接中断，但视频可能仍在生成中，请稍后查看个人中心',
            variant: 'destructive',
          })
        }
      } else {
        // 没有收到任何进度
        console.error('❌ 视频生成请求错误:', error)
        
        // 检查是否是积分不足的错误
        if (error.message && error.message.includes('积分不足')) {
          toast({
            title: '积分不足',
            description: error.message,
            variant: 'destructive',
            action: (
              <button
                onClick={() => router.push('/recharge')}
                className="rounded-lg bg-blue-500 px-4 py-2 text-sm text-white hover:bg-blue-600"
              >
                去充值
              </button>
            ),
          })
        } else {
          toast({
            title: '网络错误',
            description: '无法连接到服务器，请检查网络后重试',
            variant: 'destructive',
          })
        }
      }
    } finally {
      setGenerating(false)
    }
  }

  return (
    <main className="relative h-screen w-full overflow-hidden bg-background">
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
            <span className="font-sans text-xl font-bold text-foreground">L</span>
          </div>
          <span className="font-sans text-xl font-semibold tracking-tight text-foreground">流光艺境</span>
        </button>

        <div className="hidden items-center gap-6 md:flex">
          <span className="font-sans text-sm font-medium text-foreground">
            生成视频
          </span>
          <a href="/batch" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            批量生产
          </a>
          <a href="/templates" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            模板库
          </a>
          <a href="/inspiration" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            灵感广场
          </a>
          <a href="/community" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
            社区
          </a>
          {user && (
            <a href="/profile" className="font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground">
              个人中心
            </a>
          )}
        </div>

        <div className="flex items-center gap-3">
          {user && (
            <>
              <button
                onClick={() => router.push('/recharge')}
                className="flex items-center gap-2 rounded-lg bg-foreground/10 px-3 py-2 backdrop-blur-sm transition-all hover:bg-foreground/20"
              >
                <Coins className="h-4 w-4 text-yellow-500" />
                <span className="font-mono text-sm font-medium">{balance}</span>
              </button>
            </>
          )}
          <MagneticButton variant="secondary" onClick={() => router.push('/profile')}>
            {user ? '个人中心' : '登录'}
          </MagneticButton>
        </div>
      </nav>

      {/* 主内容 */}
      <div
        className={`relative z-10 flex h-screen items-center justify-center overflow-y-auto px-6 pt-24 transition-opacity duration-700 md:px-12 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        <div className="w-full max-w-3xl">
          {authLoading ? (
            <div className="text-center">
              <p className="font-mono text-sm text-foreground/80">加载中...</p>
            </div>
          ) : !user ? (
            /* 未登录提示 */
            <div className="rounded-2xl border border-foreground/10 bg-background/30 p-8 backdrop-blur-md md:p-12">
              <div className="text-center">
                <div className="mb-6 inline-flex h-20 w-20 items-center justify-center rounded-full bg-foreground/10">
                  <svg className="h-10 w-10 text-foreground/60" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                  </svg>
                </div>
                <h2 className="mb-3 font-sans text-3xl font-light text-foreground md:text-4xl">
                  需要登录
                </h2>
                <p className="mb-8 text-base text-foreground/80 md:text-lg">
                  请先登录后再使用AI视频生成功能
                </p>
                <div className="flex flex-col gap-4 sm:flex-row sm:justify-center">
                  <MagneticButton size="lg" variant="primary" onClick={() => router.push('/')}>
                    返回首页登录
                  </MagneticButton>
                  <MagneticButton size="lg" variant="secondary" onClick={() => router.push('/community')}>
                    浏览社区
                  </MagneticButton>
                </div>
              </div>
            </div>
          ) : (
            /* 视频生成表单 */
            <div className="rounded-2xl border border-foreground/10 bg-background/30 p-4 backdrop-blur-md sm:p-6 md:p-8 lg:p-12">
              <div className="mb-6 md:mb-8">
                <h1 className="mb-2 font-sans text-3xl font-light text-foreground sm:text-4xl md:text-5xl">
                  生成视频
                </h1>
                <p className="font-mono text-xs text-foreground/60 sm:text-sm">
                  / 使用AI创作高质量视频
                </p>
              </div>

              <form onSubmit={handleGenerate} className="space-y-6">
                {/* 提示词 */}
                <div>
                  <div className="mb-2 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                    <label className="block font-mono text-xs text-foreground/80">
                      提示词 * {optimizedPrompt && (
                        <span className="ml-2 rounded-full bg-purple-500/20 px-2 py-0.5 text-[10px] text-purple-400">
                          {useOptimized ? 'Qwen优化版' : '原始版本'}
                        </span>
                      )}
                    </label>
                    <div className="flex items-center gap-2">
                      {optimizedPrompt && (
                        <button
                          type="button"
                          onClick={togglePromptVersion}
                          disabled={generating}
                          className="flex items-center gap-1.5 rounded-lg border border-purple-500/30 bg-purple-500/10 px-2 py-1 font-mono text-[10px] text-purple-400 transition-all hover:bg-purple-500/20 disabled:opacity-40 disabled:cursor-not-allowed sm:px-3 sm:py-1.5 sm:text-xs touch-target"
                        >
                          {useOptimized ? '切换原版' : '切换优化版'}
                        </button>
                      )}
                      <button
                        type="button"
                        onClick={handleOptimizePrompt}
                        disabled={optimizing || generating || !prompt.trim()}
                        className="group flex items-center gap-1.5 rounded-lg border border-foreground/20 bg-background/50 px-2 py-1 font-mono text-[10px] text-foreground transition-all hover:bg-foreground/10 disabled:opacity-40 disabled:cursor-not-allowed sm:px-3 sm:py-1.5 sm:text-xs touch-target"
                      >
                        <Sparkles className={`h-3 w-3 sm:h-3.5 sm:w-3.5 ${optimizing ? 'animate-pulse' : 'group-hover:scale-110'} transition-transform`} />
                        {optimizing ? 'Qwen优化中...' : 'Qwen优化'}
                      </button>
                    </div>
                  </div>
                  <textarea
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="描述您想要生成的视频内容，例如：一只可爱的猫在草地上玩耍"
                    rows={4}
                    maxLength={2000}
                    required
                    disabled={generating || optimizing}
                    className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none disabled:opacity-50"
                  />
                  <div className="mt-1 flex items-center justify-between">
                    <p className="font-mono text-xs text-foreground/50">
                      💡 提示：点击"AI优化"可自动优化提示词
                    </p>
                    <p className="font-mono text-xs text-foreground/50">
                      {prompt.length}/2000
                    </p>
                  </div>
                </div>

                {/* 参考图片 */}
                <div>
                  <div className="mb-2 flex items-center justify-between">
                    <label className="block font-mono text-xs text-foreground/80">
                      参考图片（可选）
                    </label>
                  </div>
                  
                  {/* 重要警告提示 */}
                  <div className="mb-4 rounded-lg border border-orange-500/50 bg-orange-500/10 p-4">
                    <div className="flex gap-3">
                      <svg className="h-5 w-5 flex-shrink-0 text-orange-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                      </svg>
                      <div className="flex-1">
                        <h3 className="mb-1 font-sans text-sm font-semibold text-orange-400">
                          ⚠️ 肖像隐私权保护
                        </h3>
                        <p className="font-mono text-xs text-orange-300/90 leading-relaxed">
                          <strong>严禁上传真人照片！</strong> 上传真人图片会导致生成失败。<br/>
                          ✅ 可上传：数字化/虚拟角色、卡通人物、动漫形象、风景、物品<br/>
                          ❌ 禁止上传：真人照片、身份证照片、人脸特写
                        </p>
                      </div>
                    </div>
                  </div>

                  {imageFile || imageUrl ? (
                    <div className="relative">
                      <div className="overflow-hidden rounded-lg border border-foreground/20 bg-background/50">
                        <img
                          src={imageUrl || (imageFile ? URL.createObjectURL(imageFile) : '')}
                          alt="参考图片"
                          className="h-48 w-full object-cover"
                        />
                      </div>
                      <button
                        type="button"
                        onClick={handleRemoveImage}
                        disabled={generating || uploadingImage}
                        className="absolute right-2 top-2 rounded-full bg-black/50 p-2 text-white transition-all hover:bg-black/70 disabled:opacity-50"
                      >
                        <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    </div>
                  ) : (
                    <label className="block w-full cursor-pointer rounded-lg border-2 border-dashed border-foreground/20 bg-background/50 px-4 py-8 text-center transition-colors hover:border-foreground/40 hover:bg-background/70">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={handleImageUpload}
                        disabled={generating || uploadingImage}
                        className="hidden"
                      />
                      <div className="flex flex-col items-center gap-2">
                        <svg className="h-12 w-12 text-foreground/40" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                        <span className="font-sans text-sm text-foreground/60">
                          {uploadingImage ? '上传中...' : '点击上传参考图片'}
                        </span>
                        <span className="font-mono text-xs text-foreground/40">
                          支持 JPG、PNG、WEBP 格式，最大10MB
                        </span>
                        <span className="font-mono text-xs text-orange-400/80 font-semibold">
                          ⚠️ 请勿上传真人照片
                        </span>
                      </div>
                    </label>
                  )}
                </div>

                {/* 参数设置 */}
                <div className="grid gap-3 sm:gap-4 sm:grid-cols-2 md:grid-cols-3">
                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      视频比例
                    </label>
                    <select
                      value={aspectRatio}
                      onChange={(e) => setAspectRatio(e.target.value)}
                      disabled={generating}
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-3 py-2 font-sans text-sm text-foreground focus:border-foreground/40 focus:outline-none disabled:opacity-50 sm:px-4 sm:py-3 touch-target"
                    >
                      <option value="9:16">9:16（竖屏）</option>
                      <option value="16:9">16:9（横屏）</option>
                    </select>
                  </div>

                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      视频时长
                    </label>
                    <select
                      value={duration}
                      onChange={(e) => setDuration(Number(e.target.value))}
                      disabled={generating}
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-3 py-2 font-sans text-sm text-foreground focus:border-foreground/40 focus:outline-none disabled:opacity-50 sm:px-4 sm:py-3 touch-target"
                    >
                      <option value={10}>10秒</option>
                      <option value={15}>15秒</option>
                    </select>
                  </div>

                  <div className="sm:col-span-2 md:col-span-1">
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      清晰度
                    </label>
                    <select
                      value={size}
                      onChange={(e) => setSize(e.target.value)}
                      disabled={generating}
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-3 py-2 font-sans text-sm text-foreground focus:border-foreground/40 focus:outline-none disabled:opacity-50 sm:px-4 sm:py-3 touch-target"
                    >
                      <option value="small">标清</option>
                      <option value="large">高清</option>
                    </select>
                  </div>

                  {/* 超清选项（视频超分辨） */}
                  <div className="sm:col-span-2 md:col-span-3">
                    <label className="mb-2 flex items-center gap-2 font-mono text-xs text-foreground/80 touch-target">
                      <input
                        type="checkbox"
                        checked={enableSuperResolve}
                        onChange={(e) => setEnableSuperResolve(e.target.checked)}
                        disabled={generating}
                        className="h-4 w-4 cursor-pointer rounded border-foreground/20"
                      />
                      <span>启用超清（4K/60fps）</span>
                      <span className="text-yellow-500">✨AI增强</span>
                    </label>
                    <p className="mt-1 text-xs text-foreground/50">
                      使用阿里云AI技术，将视频画质提升2倍，生成超清视频
                    </p>
                  </div>
                </div>

                {/* 进度显示 */}
                {progress && (
                  <div className="rounded-lg border border-foreground/10 bg-background/20 p-6 animate-in fade-in duration-300">
                    <div className="mb-3 flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-sm font-medium text-foreground">生成进度</span>
                        {progress.status === 'running' && (
                          <div className="h-2 w-2 animate-pulse rounded-full bg-blue-500" />
                        )}
                        {progress.status === 'succeeded' && (
                          <svg className="h-4 w-4 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                          </svg>
                        )}
                        {progress.status === 'failed' && (
                          <svg className="h-4 w-4 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                        )}
                      </div>
                      <span className="font-mono text-lg font-bold text-foreground">{progress.progress}%</span>
                    </div>

                    {/* 进度条 */}
                    <div className="mb-3 h-3 overflow-hidden rounded-full bg-foreground/10">
                      <div
                        className={`h-full transition-all duration-500 ease-out ${
                          progress.status === 'succeeded' 
                            ? 'bg-gradient-to-r from-green-500 to-green-600' 
                            : progress.status === 'failed'
                            ? 'bg-gradient-to-r from-red-500 to-red-600'
                            : 'bg-gradient-to-r from-blue-500 to-purple-600'
                        }`}
                        style={{ width: `${progress.progress}%` }}
                      >
                        {progress.status === 'running' && (
                          <div className="h-full w-full animate-pulse bg-white/20" />
                        )}
                      </div>
                    </div>

                    {/* 状态文字 */}
                    <div className="flex flex-col gap-2">
                      <div className="flex items-center justify-between">
                        <p className="font-mono text-sm text-foreground/80">
                          {progress.status === 'running' && '🎬 正在生成视频，请稍候...'}
                          {progress.status === 'succeeded' && '✅ 视频生成成功！'}
                          {progress.status === 'failed' && (
                            progress.failure_reason === 'input_moderation' || 
                            progress.error?.includes('输入内容违规') ||
                            progress.error?.includes('真人照片')
                              ? '⚠️ 输入违规：可能包含真人照片'
                              : `❌ 生成失败: ${progress.error || progress.failure_reason || '未知错误'}`
                          )}
                        </p>
                        {progress.status === 'running' && (
                          <span className="font-mono text-xs text-foreground/50">预计1-3分钟</span>
                        )}
                      </div>
                      {progress.status === 'failed' && (
                        progress.failure_reason === 'input_moderation' ||
                        progress.error?.includes('输入内容违规') ||
                        progress.error?.includes('真人照片')
                      ) && (
                        <div className="rounded border border-orange-500/50 bg-orange-500/10 p-3">
                          <p className="font-mono text-xs text-orange-300 leading-relaxed">
                            <strong>提示：</strong>请确保不要上传真人照片。可以使用：<br/>
                            ✅ 数字化虚拟角色<br/>
                            ✅ 卡通/动漫人物<br/>
                            ✅ 风景、物品、建筑
                          </p>
                        </div>
                      )}
                    </div>

                    {/* 详细信息 */}
                    {progress.id && progress.id !== 'init' && (
                      <div className="mt-3 rounded border border-foreground/5 bg-foreground/5 p-2">
                        <p className="font-mono text-xs text-foreground/50">
                          任务ID: {progress.id}
                        </p>
                      </div>
                    )}
                  </div>
                )}

                {/* 提交按钮 */}
                <MagneticButton
                  type="submit"
                  size="lg"
                  variant="primary"
                  className="w-full"
                  disabled={generating}
                >
                  {generating ? '生成中...' : '开始生成'}
                </MagneticButton>

                {/* 生成成功后显示视频 */}
                {generatedVideoUrl && (
                  <div className="animate-in fade-in duration-500 rounded-lg border border-green-500/30 bg-gradient-to-br from-green-500/10 to-blue-500/10 p-6 backdrop-blur-md">
                    <div className="mb-4 flex items-center gap-2">
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-green-500/20">
                        <svg className="h-5 w-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                      </div>
                      <h3 className="font-sans text-lg font-semibold text-foreground">🎉 视频生成成功！</h3>
                    </div>

                    {/* 视频信息 */}
                    <div className="mb-4 rounded-lg border border-foreground/10 bg-background/30 p-3">
                      <div className="grid grid-cols-3 gap-2 font-mono text-xs">
                        <div>
                          <span className="text-foreground/60">比例：</span>
                          <span className="ml-1 text-foreground">{aspectRatio}</span>
                        </div>
                        <div>
                          <span className="text-foreground/60">时长：</span>
                          <span className="ml-1 text-foreground">{duration}秒</span>
                        </div>
                        <div>
                          <span className="text-foreground/60">清晰度：</span>
                          <span className="ml-1 text-foreground">
                            {enableSuperResolve ? '超清（4K/60fps）✨' : size === 'small' ? '标清' : '高清'}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    {/* 视频播放器 */}
                    <div className="mb-4 overflow-hidden rounded-lg border border-foreground/20 bg-black">
                      <video
                        src={generatedVideoUrl}
                        controls
                        autoPlay
                        loop
                        className="w-full"
                        style={{ maxHeight: '500px' }}
                      >
                        您的浏览器不支持视频播放
                      </video>
                    </div>

                    {/* 视频URL */}
                    <div className="mb-4 rounded-lg border border-foreground/10 bg-background/30 p-3">
                      <label className="mb-1 block font-mono text-xs text-foreground/60">视频链接：</label>
                      <div className="flex gap-2">
                        <input
                          type="text"
                          value={generatedVideoUrl}
                          readOnly
                          className="flex-1 rounded border border-foreground/20 bg-background/50 px-3 py-2 font-mono text-xs text-foreground"
                          onClick={(e) => e.currentTarget.select()}
                        />
                        <button
                          type="button"
                          onClick={() => {
                            navigator.clipboard.writeText(generatedVideoUrl);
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

                    {/* 操作按钮 */}
                    <div className="grid gap-3 sm:grid-cols-3">
                      <button
                        onClick={handleDownloadVideo}
                        className="flex items-center justify-center gap-2 rounded-lg border border-blue-500/50 bg-blue-500/20 px-6 py-3 font-sans text-sm font-semibold text-blue-400 transition-all hover:bg-blue-500/30 hover:scale-105"
                      >
                        <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                        </svg>
                        下载视频
                      </button>
                      {videoId && (
                        <>
                          <Link
                            href={`/video/${videoId}`}
                            className="flex items-center justify-center gap-2 rounded-lg border border-purple-500/50 bg-purple-500/20 px-6 py-3 font-sans text-sm font-semibold text-purple-400 transition-all hover:bg-purple-500/30 hover:scale-105"
                          >
                            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                            </svg>
                            查看详情
                          </Link>
                          <Link
                            href={`/profile`}
                            className="flex items-center justify-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-6 py-3 font-sans text-sm font-medium text-foreground transition-all hover:bg-foreground/10 hover:scale-105"
                          >
                            <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                            </svg>
                            个人中心
                          </Link>
                        </>
                      )}
                    </div>

                    {/* 提示 */}
                    <div className="mt-4 rounded-lg border border-foreground/10 bg-background/20 p-3">
                      <p className="font-mono text-xs text-foreground/60">
                        💡 提示：视频已保存到个人中心，可随时查看。建议立即下载保存到本地。
                      </p>
                    </div>
                  </div>
                )}

                {/* 提示信息 */}
                <div className="rounded-lg border border-foreground/10 bg-foreground/5 p-4">
                  <p className="mb-2 font-mono text-xs font-medium text-foreground/80">提示：</p>
                  <ul className="space-y-1 font-mono text-xs text-foreground/60">
                    <li>• 使用清晰、详细的英文描述能获得更好的效果</li>
                    <li>• 视频生成通常需要1-3分钟</li>
                    <li>• 生成失败会自动退还积分</li>
                  </ul>
                </div>
              </form>
            </div>
          )}
        </div>
      </div>
    </main>
  )
}
