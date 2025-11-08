'use client'

import { useState, useEffect } from 'react'
import { AppLayout } from '@/components/app-layout'
import { MagneticButton } from '@/components/magnetic-button'
import { 
  Loader2, Upload, Sparkles, Download, Trash2, Eye, Plus, 
  CheckCircle, AlertCircle, Edit2, Image as ImageIcon, FileText,
  Wand2, Copy, RefreshCw, Play, Pause
} from 'lucide-react'
import { apiClient } from '@/lib/api/client'
import { useToast } from '@/hooks/use-toast'
import { uploadImage } from '@/lib/api/upload'
import { optimizePrompt } from '@/lib/api/ai'

// 生成模式
type GenerationMode = '1:N' | 'N:N' | 'M:N'

// 提示词生成方式
type PromptMode = 'ai' | 'manual' | 'template' | 'direct'

// 视频类型
const VIDEO_TYPES = [
  { id: 'marketing', name: '营销广告', description: '产品宣传、品牌推广', template: '创建一个吸引人的产品展示视频，突出产品的核心卖点和价值' },
  { id: 'education', name: '教育培训', description: '课程讲解、知识分享', template: '制作一个清晰易懂的教学视频，循序渐进地讲解知识点' },
  { id: 'entertainment', name: '娱乐内容', description: '搞笑、音乐、舞蹈', template: '创作一个轻松有趣的娱乐短视频，吸引观众注意力' },
  { id: 'food', name: '美食制作', description: '烹饪、探店、食谱', template: '展示美食制作过程，突出食材的新鲜和制作的精致' },
  { id: 'travel', name: '旅游风光', description: '景点介绍、旅行vlog', template: '展现旅游目的地的美景和特色，营造向往氛围' },
  { id: 'fitness', name: '健身运动', description: '训练教程、运动示范', template: '演示标准的健身动作，强调正确姿势和训练效果' },
  { id: 'lifestyle', name: '生活方式', description: '日常vlog、家居生活', template: '记录美好的生活片段，传递积极向上的生活态度' },
  { id: 'tech', name: '科技数码', description: '产品评测、科技资讯', template: '介绍科技产品的功能特点，展示创新技术的应用' },
  { id: 'fashion', name: '时尚美妆', description: '穿搭、化妆教程', template: '展示时尚穿搭或化妆技巧，突出风格和美感' },
  { id: 'business', name: '商业财经', description: '创业、理财、商业分析', template: '分析商业趋势和财经知识，提供专业见解' },
]

interface BatchTask {
  id: string
  // 图片相关
  hasImage: boolean
  imageFile?: File
  imageUrl: string
  imagePreview: string
  // 提示词相关
  promptMode: PromptMode
  prompt: string
  videoType: string
  // 生成状态
  status: 'editing' | 'generating_prompt' | 'ready' | 'generating' | 'completed' | 'error'
  progress: number
  videoUrl?: string
  error?: string
  videoId?: number  // 后端返回的视频ID
  // 视频参数
  aspectRatio: '16:9' | '9:16' 
  duration: number
}

export default function BatchGeneratePage() {
  const { toast } = useToast()
  const [tasks, setTasks] = useState<BatchTask[]>([])
  const [generationMode, setGenerationMode] = useState<GenerationMode>('N:N')
  const [selectedRows, setSelectedRows] = useState<Set<string>>(new Set())
  const [isGenerating, setIsGenerating] = useState(false)

  // 添加新任务行
  const addNewTask = () => {
    const newTask: BatchTask = {
      id: Date.now().toString() + Math.random(),
      hasImage: false,
      imageUrl: '',
      imagePreview: '',
      promptMode: 'ai',
      prompt: '',
      videoType: 'marketing',
      status: 'editing',
      progress: 0,
      aspectRatio: '9:16',
      duration: 10,
    }
    setTasks(prev => [...prev, newTask])
  }

  // 批量添加任务（用于1:N和M:N模式）
  const batchAddTasks = (count: number) => {
    const newTasks: BatchTask[] = Array.from({ length: count }, (_, i) => ({
      id: Date.now().toString() + Math.random() + i,
      hasImage: false,
      imageUrl: '',
      imagePreview: '',
      promptMode: 'ai',
      prompt: '',
      videoType: 'marketing',
      status: 'editing',
      progress: 0,
      aspectRatio: '9:16',
      duration: 10,
    }))
    setTasks(prev => [...prev, ...newTasks])
  }

  // 上传图片
  const handleImageUpload = async (taskId: string, file: File) => {
    if (!file.type.startsWith('image/')) {
      toast({
        title: '错误',
        description: '请上传图片文件',
        variant: 'destructive',
      })
      return
    }

    if (file.size > 10 * 1024 * 1024) {
      toast({
        title: '错误',
        description: '图片大小不能超过10MB',
        variant: 'destructive',
      })
      return
    }

    const preview = URL.createObjectURL(file)
    
    setTasks(prev => prev.map(task => 
      task.id === taskId 
        ? { ...task, imageFile: file, imagePreview: preview, hasImage: true }
        : task
    ))
  }

  // 批量上传图片
  const handleBatchImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || [])
    if (files.length === 0) return

    // 根据模式决定如何处理
    if (generationMode === '1:N') {
      // 1:N - 一张图片生成多个视频
      if (files.length !== 1) {
        toast({
          title: '提示',
          description: '1:N模式只能上传一张图片',
          variant: 'default',
        })
        return
      }
      
      const file = files[0]
      const preview = URL.createObjectURL(file)
      
      // 所有任务共享同一张图片
      setTasks(prev => prev.map(task => ({
        ...task,
        imageFile: file,
        imagePreview: preview,
        hasImage: true,
      })))
      
      toast({
        title: '上传成功',
        description: '所有任务将使用这张图片',
      })
    } else if (generationMode === 'M:N') {
      // M:N - 多张图片生成多个视频
      const newTasks: BatchTask[] = files.map((file, i) => {
        const preview = URL.createObjectURL(file)
        return {
          id: Date.now().toString() + Math.random() + i,
          hasImage: true,
          imageFile: file,
          imageUrl: '',
          imagePreview: preview,
          promptMode: 'ai' as PromptMode,
          prompt: '',
          videoType: 'marketing',
          status: 'editing' as const,
          progress: 0,
          aspectRatio: '9:16' as const,
          duration: 15,
        }
      })
      
      setTasks(prev => [...prev, ...newTasks])
      
      toast({
        title: '上传成功',
        description: `已添加 ${files.length} 个任务`,
      })
    } else {
      // N:N - 一对一
      const validTasks = tasks.filter(t => !t.hasImage).slice(0, files.length)
      
      files.forEach((file, i) => {
        if (validTasks[i]) {
          const preview = URL.createObjectURL(file)
          setTasks(prev => prev.map(task => 
            task.id === validTasks[i].id
              ? { ...task, imageFile: file, imagePreview: preview, hasImage: true }
              : task
          ))
        }
      })
      
      toast({
        title: '上传成功',
        description: `已为 ${Math.min(validTasks.length, files.length)} 个任务添加图片`,
      })
    }
  }

  // 生成提示词 - 使用Gemini AI真实生成
  const generatePrompt = async (taskId: string) => {
    setTasks(prev => prev.map(task => 
      task.id === taskId 
        ? { ...task, status: 'generating_prompt' }
        : task
    ))

    try {
      const task = tasks.find(t => t.id === taskId)
      if (!task) return

      // 根据提示词模式决定如何生成
      let generatedPrompt = ''
      
      if (task.promptMode === 'template') {
        // 模板模式：直接使用模板
        const videoType = VIDEO_TYPES.find(t => t.id === task.videoType)
        generatedPrompt = videoType?.template || '精美的视频内容，高清画质，专业制作'
        
        setTasks(prev => prev.map(t => 
          t.id === taskId 
            ? { ...t, prompt: generatedPrompt, status: 'ready' }
            : t
        ))

        toast({
          title: '成功',
          description: '已导入模板提示词',
        })
      } else if (task.promptMode === 'direct') {
        // 直接生成模式：不需要提示词
        setTasks(prev => prev.map(t => 
          t.id === taskId 
            ? { ...t, prompt: '直接生成视频', status: 'ready' }
            : t
        ))

        toast({
          title: '成功',
          description: '已设置为直接生成模式',
        })
      } else if (task.promptMode === 'manual') {
        // 手动模式：用户自己输入，这里不做处理
        setTasks(prev => prev.map(t => 
          t.id === taskId 
            ? { ...t, status: 'ready' }
            : t
        ))
      } else {
        // AI模式：调用Qwen API生成专业提示词
        console.log('🤖 开始AI生成提示词，任务ID:', taskId)
        
        // 先上传图片（如果有）
        let imageUrl = task.imageUrl
        if (task.hasImage && task.imageFile && !task.imageUrl) {
          console.log('📤 上传图片中...')
          try {
            const uploadResult = await uploadImage(task.imageFile)
            imageUrl = typeof uploadResult === 'string' ? uploadResult : (uploadResult as any).url
            console.log('✅ 图片上传成功:', imageUrl)
            setTasks(prev => prev.map(t => 
              t.id === taskId 
                ? { ...t, imageUrl }
                : t
            ))
          } catch (uploadError: any) {
            console.error('❌ 图片上传失败:', uploadError)
            toast({
              title: '警告',
              description: '图片上传失败，将不使用图片生成提示词',
              variant: 'destructive',
            })
          }
        }

        // 构建基础描述
        const videoType = VIDEO_TYPES.find(t => t.id === task.videoType)
        const basePrompt = task.prompt || videoType?.description || '创作一个吸引人的视频内容'
        
        console.log('📝 基础提示词:', basePrompt)
        console.log('🖼️ 图片URL:', imageUrl)
        console.log('🎬 视频类型:', task.videoType)

        // 调用AI优化提示词API
        console.log('🚀 调用Qwen API...')
        const response = await apiClient.post<{ 
          success?: boolean
          chinese?: string
          english?: string
          error?: string
        }>('/api/ai/optimize-prompt', {
          prompt: basePrompt,
          imageUrl: imageUrl || undefined,
          videoType: task.videoType,
          duration: task.duration,
          aspectRatio: task.aspectRatio,
        })

        console.log('📥 API响应:', response)
        console.log('📥 response.success:', response.success)
        console.log('📥 response.chinese:', response.chinese)
        console.log('📥 response.english:', response.english)

        // 获取生成的中文提示词（用户查看）
        if (!response.success) {
          console.error('❌ API返回失败:', response.error)
          throw new Error(response.error || '提示词生成失败')
        }
        
        generatedPrompt = response.chinese || response.english || basePrompt
        console.log('✅ 最终提示词:', generatedPrompt.substring(0, 100) + '...')
        console.log('✅ 来源:', response.chinese ? 'chinese' : response.english ? 'english' : 'basePrompt')

        setTasks(prev => prev.map(t => 
          t.id === taskId 
            ? { ...t, prompt: generatedPrompt, status: 'ready', imageUrl }
            : t
        ))

        toast({
          title: '成功',
          description: 'Qwen AI已生成专业提示词',
        })
      }

    } catch (error: any) {
      console.error('生成提示词失败:', error)
      setTasks(prev => prev.map(t => 
        t.id === taskId 
          ? { ...t, status: 'error', error: '生成提示词失败' }
          : t
      ))
      
      toast({
        title: '失败',
        description: error.message || '生成提示词失败',
        variant: 'destructive',
      })
    }
  }

  // 批量生成提示词
  const batchGeneratePrompts = async () => {
    const tasksToGenerate = selectedRows.size > 0
      ? tasks.filter(t => selectedRows.has(t.id) && !t.prompt)
      : tasks.filter(t => !t.prompt)

    for (const task of tasksToGenerate) {
      await generatePrompt(task.id)
    }
  }

  // 开始生成视频 - 使用批量生成API
  const startGeneration = async () => {
    const readyTasks = selectedRows.size > 0
      ? tasks.filter(t => selectedRows.has(t.id) && t.status === 'ready' && t.prompt)
      : tasks.filter(t => t.status === 'ready' && t.prompt)

    if (readyTasks.length === 0) {
      toast({
        title: '提示',
        description: '没有准备就绪的任务',
        variant: 'default',
      })
      return
    }

    setIsGenerating(true)

    try {
      // 上传所有需要的图片
      const tasksWithUrls = [...tasks]
      for (let i = 0; i < tasksWithUrls.length; i++) {
        const task = tasksWithUrls[i]
        const isReady = readyTasks.find(rt => rt.id === task.id)
        if (isReady && task.hasImage && task.imageFile && !task.imageUrl) {
          try {
            const result = await uploadImage(task.imageFile)
            const url = typeof result === 'string' ? result : (result as any).url
            tasksWithUrls[i] = { ...task, imageUrl: url }
          } catch (error: any) {
            console.error(`图片上传失败 (任务${task.id}):`, error)
          }
        }
      }
      setTasks(tasksWithUrls)

      // 构建批量生成请求
      const readyTasksWithUrls = tasksWithUrls.filter(t => readyTasks.find(rt => rt.id === t.id))
      const batchRequest = {
        tasks: readyTasksWithUrls.map(task => ({
          prompt: task.prompt,
          url: task.imageUrl || undefined,
          aspectRatio: task.aspectRatio,
          duration: task.duration,
          videoType: task.videoType,
          autoOptimize: false, // 已经优化过了
        }))
      }

      // 调用批量生成API
      const response = await apiClient.post<{ taskIds?: number[] }>('/api/videos/batch-generate', batchRequest)
      const taskIds = response.taskIds || []

      // 标记所有任务为生成中
      setTasks(prev => prev.map(t => {
        const index = readyTasks.findIndex(rt => rt.id === t.id)
        if (index !== -1 && taskIds[index]) {
          return { ...t, status: 'generating', progress: 0, videoId: taskIds[index] }
        }
        return t
      }))

      toast({
        title: '开始生成',
        description: `已提交 ${readyTasks.length} 个视频生成任务`,
      })

      // 开始轮询状态
      pollBatchStatus(taskIds, readyTasks.map(t => t.id))

    } catch (error: any) {
      console.error('批量生成失败:', error)
      toast({
        title: '失败',
        description: error.message || '批量生成失败',
        variant: 'destructive',
      })
      setIsGenerating(false)
    }
  }

  // 轮询批量任务状态
  const pollBatchStatus = (videoIds: number[], taskIds: string[]) => {
    const interval = setInterval(async () => {
      try {
        const response = await apiClient.get<{ tasks?: any[] }>(`/api/videos/batch-status?taskIds=${videoIds.join(',')}`)
        const statusList = response.tasks || []

        setTasks(prev => prev.map(t => {
          const taskIndex = taskIds.findIndex(tid => tid === t.id)
          if (taskIndex !== -1) {
            const status = statusList[taskIndex]
            if (status) {
              return {
                ...t,
                progress: status.progress || 0,
                status: status.status === 'succeeded' ? 'completed' : 
                        status.status === 'failed' ? 'error' : 'generating',
                videoUrl: status.videoUrl,
                error: status.error
              }
            }
          }
          return t
        }))

        // 检查是否所有任务都完成了
        const allComplete = statusList.every((s: any) => 
          s.status === 'succeeded' || s.status === 'failed'
        )

        if (allComplete) {
          clearInterval(interval)
          setIsGenerating(false)
          toast({
            title: '生成完成',
            description: `所有任务已处理完成`,
          })
        }

      } catch (error: any) {
        console.error('状态查询失败:', error)
      }
    }, 3000) // 每3秒查询一次

    // 5分钟后停止轮询
    setTimeout(() => {
      clearInterval(interval)
      setIsGenerating(false)
    }, 5 * 60 * 1000)
  }

  // 更新任务
  const updateTask = (taskId: string, updates: Partial<BatchTask>) => {
    setTasks(prev => prev.map(task => 
      task.id === taskId ? { ...task, ...updates } : task
    ))
  }

  // 删除任务
  const deleteTask = (taskId: string) => {
    setTasks(prev => prev.filter(t => t.id !== taskId))
    setSelectedRows(prev => {
      const newSet = new Set(prev)
      newSet.delete(taskId)
      return newSet
    })
  }

  // 批量删除
  const batchDelete = () => {
    setTasks(prev => prev.filter(t => !selectedRows.has(t.id)))
    setSelectedRows(new Set())
  }

  // 复制任务
  const duplicateTask = (taskId: string) => {
    const task = tasks.find(t => t.id === taskId)
    if (!task) return

    const newTask: BatchTask = {
      ...task,
      id: Date.now().toString() + Math.random(),
      status: 'editing',
      progress: 0,
      videoUrl: undefined,
    }
    setTasks(prev => [...prev, newTask])
  }

  // 切换行选择
  const toggleRowSelection = (taskId: string) => {
    setSelectedRows(prev => {
      const newSet = new Set(prev)
      if (newSet.has(taskId)) {
        newSet.delete(taskId)
      } else {
        newSet.add(taskId)
      }
      return newSet
    })
  }

  // 全选/取消全选
  const toggleSelectAll = () => {
    if (selectedRows.size === tasks.length) {
      setSelectedRows(new Set())
    } else {
      setSelectedRows(new Set(tasks.map(t => t.id)))
    }
  }

  const getStatusColor = (status: BatchTask['status']) => {
    switch (status) {
      case 'editing': return 'text-gray-500'
      case 'generating_prompt': return 'text-blue-500'
      case 'ready': return 'text-green-500'
      case 'generating': return 'text-purple-500'
      case 'completed': return 'text-green-600'
      case 'error': return 'text-red-500'
    }
  }

  const getStatusText = (status: BatchTask['status']) => {
    switch (status) {
      case 'editing': return '编辑中'
      case 'generating_prompt': return '生成提示词...'
      case 'ready': return '就绪'
      case 'generating': return '生成中...'
      case 'completed': return '已完成'
      case 'error': return '失败'
    }
  }

  return (
    <AppLayout>
      <div className="container mx-auto max-w-[1800px] px-4 py-6 sm:px-6 sm:py-12">
        {/* 标题区域 */}
        <div className="mb-6 sm:mb-8">
          <div className="mb-3 sm:mb-4 inline-block rounded-full border border-foreground/20 bg-foreground/15 px-3 py-1 sm:px-4 sm:py-1.5 backdrop-blur-md">
            <p className="font-mono text-[10px] sm:text-xs text-foreground/90">批量生产中心</p>
          </div>
          <h1 className="mb-2 font-sans text-3xl sm:text-4xl md:text-5xl font-light tracking-tight text-foreground">
            批量创作工作台
          </h1>
          <p className="text-sm sm:text-base md:text-lg text-foreground/80">
            类似飞书多维表格的强大批量生成系统
          </p>
        </div>

        {/* 工具栏 */}
        <div className="mb-6 rounded-2xl border border-foreground/10 bg-background/30 p-6 backdrop-blur-md">
          <div className="flex flex-wrap items-center gap-4">
            {/* 生成模式选择 */}
            <div className="flex items-center gap-2">
              <span className="font-mono text-sm text-foreground/80">生成模式：</span>
              <div className="flex gap-1 rounded-lg border border-foreground/20 bg-background/50 p-1">
                {(['1:N', 'N:N', 'M:N'] as GenerationMode[]).map(mode => (
                  <button
                    key={mode}
                    onClick={() => setGenerationMode(mode)}
                    className={`rounded px-3 py-1 font-mono text-xs transition-all ${
                      generationMode === mode
                        ? 'bg-[#e19136] text-white'
                        : 'text-foreground/60 hover:text-foreground'
                    }`}
                  >
                    {mode}
                  </button>
                ))}
              </div>
              <span className="ml-2 font-mono text-xs text-foreground/60">
                {generationMode === '1:N' && '一张图生成多个视频'}
                {generationMode === 'N:N' && '一对一生成'}
                {generationMode === 'M:N' && '多张图生成多个视频'}
              </span>
            </div>

            <div className="ml-auto flex items-center gap-2">
              {/* 批量上传图片 */}
              <label className="cursor-pointer">
                <input
                  type="file"
                  multiple={generationMode !== '1:N'}
                  accept="image/*"
                  onChange={handleBatchImageUpload}
                  className="hidden"
                />
                <button className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground transition-colors hover:bg-background/80">
                  <Upload className="h-4 w-4" />
                  批量上传图片
                </button>
              </label>

              <button
                onClick={batchGeneratePrompts}
                disabled={tasks.length === 0 || isGenerating}
                className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground transition-colors hover:bg-background/80 disabled:opacity-50"
              >
                <Wand2 className="h-4 w-4" />
                批量生成提示词
              </button>

              <MagneticButton onClick={startGeneration} disabled={isGenerating || tasks.filter(t => t.status === 'ready').length === 0}>
                <Play className="mr-2 h-4 w-4" />
                {isGenerating ? '生成中...' : '开始生成视频'}
              </MagneticButton>

              <button
                onClick={async () => {
                  await batchGeneratePrompts()
                  // 等待提示词生成完成后自动开始生成视频
                  setTimeout(() => {
                    startGeneration()
                  }, 2000)
                }}
                disabled={tasks.length === 0 || isGenerating}
                className="flex items-center gap-2 rounded-lg bg-gradient-to-r from-[#e19136] to-[#d4822f] px-4 py-2 font-sans text-sm text-white transition-all hover:from-[#d4822f] hover:to-[#c67329] disabled:opacity-50"
              >
                <Sparkles className="h-4 w-4" />
                一键批量生成
              </button>

              <button
                onClick={addNewTask}
                className="flex items-center gap-2 rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground transition-colors hover:bg-background/80"
              >
                <Plus className="h-4 w-4" />
                添加任务
              </button>

              {selectedRows.size > 0 && (
                <button
                  onClick={batchDelete}
                  className="flex items-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-2 font-sans text-sm text-red-500 transition-colors hover:bg-red-500/20"
                >
                  <Trash2 className="h-4 w-4" />
                  删除选中 ({selectedRows.size})
                </button>
              )}
            </div>
          </div>

          {/* 统计信息 */}
          <div className="mt-4 flex gap-6 border-t border-foreground/10 pt-4">
            <div className="font-mono text-xs text-foreground/60">
              总任务：<span className="text-foreground">{tasks.length}</span>
            </div>
            <div className="font-mono text-xs text-foreground/60">
              就绪：<span className="text-green-500">{tasks.filter(t => t.status === 'ready').length}</span>
            </div>
            <div className="font-mono text-xs text-foreground/60">
              生成中：<span className="text-purple-500">{tasks.filter(t => t.status === 'generating').length}</span>
            </div>
            <div className="font-mono text-xs text-foreground/60">
              已完成：<span className="text-green-600">{tasks.filter(t => t.status === 'completed').length}</span>
            </div>
            <div className="font-mono text-xs text-foreground/60">
              失败：<span className="text-red-500">{tasks.filter(t => t.status === 'error').length}</span>
            </div>
          </div>
        </div>

        {/* 表格区域 */}
        <div className="rounded-2xl border border-foreground/10 bg-background/30 backdrop-blur-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[1400px]">
              <thead className="sticky top-0 z-10">
                <tr className="border-b border-foreground/10 bg-foreground/5">
                  <th className="w-12 p-3">
                    <input
                      type="checkbox"
                      checked={tasks.length > 0 && selectedRows.size === tasks.length}
                      onChange={toggleSelectAll}
                      className="h-4 w-4 cursor-pointer rounded border-foreground/20"
                    />
                  </th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">ID</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">图片</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">提示词模式</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">视频类型</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">提示词</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">比例/时长</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">状态</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">进度</th>
                  <th className="p-3 text-left font-mono text-xs text-foreground/80">操作</th>
                </tr>
              </thead>
              <tbody>
                {tasks.map((task, index) => (
                  <tr key={task.id} className="border-b border-foreground/5 hover:bg-foreground/5">
                    <td className="p-3">
                      <input
                        type="checkbox"
                        checked={selectedRows.has(task.id)}
                        onChange={() => toggleRowSelection(task.id)}
                        className="h-4 w-4 cursor-pointer rounded border-foreground/20"
                      />
                    </td>
                    <td className="p-3 font-mono text-xs text-foreground/60">#{index + 1}</td>
                    <td className="p-3">
                      {task.hasImage && task.imagePreview ? (
                        <img
                          src={task.imagePreview}
                          alt="Preview"
                          className="h-12 w-12 rounded object-cover"
                        />
                      ) : (
                        <label className="flex h-12 w-12 cursor-pointer items-center justify-center rounded border border-dashed border-foreground/20 bg-foreground/5 transition-colors hover:bg-foreground/10">
                          <input
                            type="file"
                            accept="image/*"
                            onChange={(e) => {
                              const file = e.target.files?.[0]
                              if (file) handleImageUpload(task.id, file)
                            }}
                            className="hidden"
                          />
                          <ImageIcon className="h-5 w-5 text-foreground/40" />
                        </label>
                      )}
                    </td>
                    <td className="p-3">
                      <select
                        value={task.promptMode}
                        onChange={(e) => updateTask(task.id, { promptMode: e.target.value as PromptMode })}
                        disabled={task.status === 'generating' || task.status === 'completed'}
                        className="w-full rounded border border-foreground/20 bg-background/50 px-2 py-1 font-mono text-xs text-foreground disabled:opacity-50"
                      >
                        <option value="ai">AI生成</option>
                        <option value="template">使用模板</option>
                        <option value="manual">手动输入</option>
                        <option value="direct">直接生成</option>
                      </select>
                    </td>
                    <td className="p-3">
                      <select
                        value={task.videoType}
                        onChange={(e) => updateTask(task.id, { videoType: e.target.value })}
                        disabled={task.status === 'generating' || task.status === 'completed'}
                        className="w-full rounded border border-foreground/20 bg-background/50 px-2 py-1 font-sans text-xs text-foreground disabled:opacity-50"
                      >
                        {VIDEO_TYPES.map(type => (
                          <option key={type.id} value={type.id}>{type.name}</option>
                        ))}
                      </select>
                    </td>
                    <td className="p-3">
                      <div className="flex items-center gap-2">
                        <textarea
                          value={task.prompt}
                          onChange={(e) => updateTask(task.id, { prompt: e.target.value })}
                          disabled={task.status === 'generating' || task.status === 'completed' || task.promptMode === 'direct'}
                          placeholder={task.promptMode === 'direct' ? '直接生成，无需提示词' : '点击生成按钮自动生成...'}
                          className="min-w-[300px] resize-none rounded border border-foreground/20 bg-background/50 px-3 py-2 font-sans text-xs text-foreground disabled:opacity-50"
                          rows={2}
                        />
                        {task.promptMode !== 'manual' && task.promptMode !== 'direct' && (
                          <button
                            onClick={() => generatePrompt(task.id)}
                            disabled={task.status === 'generating_prompt' || task.status === 'generating' || task.status === 'completed'}
                            className="rounded border border-foreground/20 bg-background/50 p-2 transition-colors hover:bg-background/80 disabled:opacity-50"
                            title="生成提示词"
                          >
                            <Sparkles className="h-4 w-4 text-foreground" />
                          </button>
                        )}
                      </div>
                    </td>
                    <td className="p-3">
                      <div className="space-y-1">
                        <select
                          value={task.aspectRatio}
                          onChange={(e) => updateTask(task.id, { aspectRatio: e.target.value as any })}
                          disabled={task.status === 'generating' || task.status === 'completed'}
                          className="w-full rounded border border-foreground/20 bg-background/50 px-2 py-1 font-mono text-xs text-foreground disabled:opacity-50"
                        >
                          <option value="9:16">9:16 竖屏</option>
                          <option value="16:9">16:9 横屏</option>
                        </select>
                        <select
                          value={task.duration}
                          onChange={(e) => updateTask(task.id, { duration: parseInt(e.target.value) })}
                          disabled={task.status === 'generating' || task.status === 'completed'}
                          className="w-full rounded border border-foreground/20 bg-background/50 px-2 py-1 font-mono text-xs text-foreground disabled:opacity-50"
                        >
                          <option value="10">10秒</option>
                          <option value="15">15秒</option>
                        </select>
                      </div>
                    </td>
                    <td className="p-3">
                      <span className={`font-mono text-xs ${getStatusColor(task.status)}`}>
                        {getStatusText(task.status)}
                      </span>
                      {task.error && (
                        <p className="mt-1 font-mono text-xs text-red-500">{task.error}</p>
                      )}
                    </td>
                    <td className="p-3">
                      {task.status === 'generating' && (
                        <div className="w-24">
                          <div className="h-2 overflow-hidden rounded-full bg-foreground/10">
                            <div
                              className="h-full rounded-full bg-[#e19136] transition-all"
                              style={{ width: `${task.progress}%` }}
                            />
                          </div>
                          <p className="mt-1 font-mono text-xs text-foreground/60">{task.progress}%</p>
                        </div>
                      )}
                    </td>
                    <td className="p-3">
                      <div className="flex items-center gap-1">
                        {task.status === 'completed' && task.videoUrl && (
                          <>
                            <button
                              onClick={() => window.open(task.videoUrl, '_blank')}
                              className="rounded border border-foreground/20 bg-background/50 p-1.5 transition-colors hover:bg-background/80"
                              title="预览"
                            >
                              <Eye className="h-4 w-4 text-foreground" />
                            </button>
                            <button
                              onClick={() => {
                                const a = document.createElement('a')
                                a.href = task.videoUrl!
                                a.download = `video-${task.id}.mp4`
                                a.click()
                              }}
                              className="rounded border border-foreground/20 bg-background/50 p-1.5 transition-colors hover:bg-background/80"
                              title="下载"
                            >
                              <Download className="h-4 w-4 text-foreground" />
                            </button>
                          </>
                        )}
                        <button
                          onClick={() => duplicateTask(task.id)}
                          className="rounded border border-foreground/20 bg-background/50 p-1.5 transition-colors hover:bg-background/80"
                          title="复制"
                        >
                          <Copy className="h-4 w-4 text-foreground" />
                        </button>
                        <button
                          onClick={() => deleteTask(task.id)}
                          disabled={task.status === 'generating'}
                          className="rounded border border-red-500/20 bg-red-500/10 p-1.5 transition-colors hover:bg-red-500/20 disabled:opacity-50"
                          title="删除"
                        >
                          <Trash2 className="h-4 w-4 text-red-500" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* 空状态 */}
          {tasks.length === 0 && (
            <div className="p-24 text-center">
              <FileText className="mx-auto mb-4 h-16 w-16 text-foreground/40" />
              <p className="mb-2 font-sans text-lg text-foreground">开始创建任务</p>
              <p className="mb-6 font-mono text-sm text-foreground/60">
                类似飞书多维表格，强大的批量视频生成工具
              </p>
              <MagneticButton onClick={addNewTask}>
                <Plus className="mr-2 h-4 w-4" />
                创建第一个任务
              </MagneticButton>
            </div>
          )}
        </div>

        {/* 快速批量添加 */}
        {tasks.length > 0 && (
          <div className="mt-6 rounded-2xl border border-foreground/10 bg-background/30 p-6 backdrop-blur-md">
            <div className="flex items-center gap-4">
              <span className="font-mono text-sm text-foreground/80">快速批量添加：</span>
              {[5, 10, 20, 50].map(count => (
                <button
                  key={count}
                  onClick={() => batchAddTasks(count)}
                  className="rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-mono text-xs text-foreground transition-colors hover:bg-background/80"
                >
                  +{count} 个任务
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}
