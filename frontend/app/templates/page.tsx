'use client'

import { useState, useEffect } from 'react'
import { AppLayout } from '@/components/app-layout'
import { MagneticButton } from '@/components/magnetic-button'
import { Loader2, Sparkles, Play, Heart, TrendingUp, Search } from 'lucide-react'
import { apiClient } from '@/lib/api/client'
import { useToast } from '@/hooks/use-toast'

const categories = [
  { id: 'all', name: '全部' },
  { id: '旅行', name: '旅行' },
  { id: '健身', name: '健身' },
  { id: '美食', name: '美食' },
  { id: '广告营销', name: '广告营销' },
  { id: '健康养生', name: '健康养生' },
  { id: '科普动画', name: '科普动画' },
  { id: '短剧小说', name: '短剧小说' },
]

export default function TemplatesPage() {
  const { toast } = useToast()
  const [category, setCategory] = useState('all')
  const [templates, setTemplates] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedTemplate, setSelectedTemplate] = useState<any>(null)
  const [showDialog, setShowDialog] = useState(false)
  
  // 使用模板的状态
  const [userInput, setUserInput] = useState('')
  const [variables, setVariables] = useState<Record<string, string>>({})
  const [imageUrl, setImageUrl] = useState('')
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    loadTemplates()
  }, [category])

  const loadTemplates = async () => {
    setLoading(true)
    try {
      const params = category !== 'all' ? { category } : {}
      const response = await apiClient.get('/api/templates', { params })
      setTemplates(response.data?.templates || [])
    } catch (error) {
      console.error('加载模板失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const openTemplateDialog = async (template: any) => {
    try {
      const response: any = await apiClient.get(`/api/templates/${template.id}`)
      setSelectedTemplate(response)
      
      // 初始化变量
      const initialVars: Record<string, string> = {}
      response.variables?.forEach((v: any) => {
        initialVars[v.variable_name] = v.default_value || ''
      })
      setVariables(initialVars)
      
      setShowDialog(true)
    } catch (error) {
      toast({ title: '错误', description: '加载模板详情失败', variant: 'destructive' })
    }
  }

  const handleUseTemplate = async () => {
    if (!userInput) {
      toast({ title: '错误', description: '请输入您的需求', variant: 'destructive' })
      return
    }

    setGenerating(true)
    try {
      await apiClient.post('/api/templates/use', {
        templateId: selectedTemplate.id,
        userInput,
        variables,
        imageUrl: imageUrl || null,
        useFreeTrial: false
      })
      
      toast({ 
        title: '🎉 视频正在生成', 
        description: '请稍后在个人中心查看'
      })
      
      setShowDialog(false)
      setUserInput('')
      setVariables({})
      setImageUrl('')
    } catch (error: any) {
      toast({ 
        title: '错误', 
        description: error.response?.data?.detail || '生成失败',
        variant: 'destructive' 
      })
    } finally {
      setGenerating(false)
    }
  }

  return (
    <AppLayout>
      <div className="container mx-auto max-w-7xl px-6 py-12">
        {/* 标题 */}
        <div className="mb-12 space-y-4">
          <div className="inline-block rounded-full border border-foreground/20 bg-foreground/15 px-4 py-1.5 backdrop-blur-md">
            <p className="font-mono text-xs text-foreground/90">模板库</p>
          </div>
          <h1 className="font-sans text-6xl font-light tracking-tight text-foreground">
            专业视频模板
          </h1>
          <p className="max-w-2xl text-lg text-foreground/80">
            选择模板，快速生成专业视频内容
          </p>
        </div>

        {/* 分类选择 */}
        <div className="mb-8 flex flex-wrap gap-3">
          {categories.map((cat) => (
            <button
              key={cat.id}
              onClick={() => setCategory(cat.id)}
              className={`rounded-full border px-5 py-2 font-sans text-sm transition-all ${
                category === cat.id
                  ? 'border-foreground/40 bg-foreground/15 text-foreground'
                  : 'border-foreground/20 bg-background/30 text-foreground/60 backdrop-blur-md hover:bg-background/50'
              }`}
            >
              {cat.name}
            </button>
          ))}
        </div>

        {/* 模板列表 */}
        {loading ? (
          <div className="flex justify-center py-24">
            <Loader2 className="h-12 w-12 animate-spin text-[#e19136]" />
          </div>
        ) : templates.length === 0 ? (
          <div className="rounded-2xl border border-foreground/10 bg-background/30 p-24 text-center backdrop-blur-md">
            <Sparkles className="mx-auto mb-4 h-16 w-16 text-foreground/40" />
            <p className="font-sans text-lg text-foreground/60">暂无模板</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {templates.map(template => (
              <div
                key={template.id}
                className="group cursor-pointer overflow-hidden rounded-2xl border border-foreground/10 bg-background/30 backdrop-blur-md transition-all duration-300 hover:scale-[1.02] hover:border-foreground/20"
                onClick={() => openTemplateDialog(template)}
              >
                {/* 预览图 */}
                <div className="relative aspect-video overflow-hidden bg-foreground/5">
                  {template.preview_image ? (
                    <img
                      src={template.preview_image}
                      alt={template.name}
                      className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                    />
                  ) : (
                    <div className="flex h-full items-center justify-center">
                      <Play className="h-12 w-12 text-foreground/40" />
                    </div>
                  )}
                  
                  {/* 热门标签 */}
                  {template.is_hot && (
                    <div className="absolute right-3 top-3 rounded-full border border-[#e19136]/40 bg-[#e19136]/20 px-3 py-1 backdrop-blur-sm">
                      <div className="flex items-center gap-1">
                        <TrendingUp className="h-3 w-3 text-[#e19136]" />
                        <span className="font-mono text-xs text-foreground">热门</span>
                      </div>
                    </div>
                  )}
                </div>

                {/* 信息 */}
                <div className="p-5">
                  <div className="mb-2 flex items-center justify-between">
                    <h3 className="font-sans text-lg font-medium text-foreground">
                      {template.name}
                    </h3>
                    <span className="rounded-full border border-foreground/20 bg-foreground/10 px-3 py-1 font-mono text-xs text-foreground/80">
                      {template.category}
                    </span>
                  </div>
                  <p className="mb-4 line-clamp-2 font-sans text-sm text-foreground/70">
                    {template.description}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-foreground/60">
                    <div className="flex items-center gap-1">
                      <Heart className="h-3 w-3" />
                      {template.used_count || 0}次使用
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* 使用模板对话框 */}
        {showDialog && selectedTemplate && (
          <div
            className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm"
            onClick={() => setShowDialog(false)}
          >
            <div
              className="relative m-6 w-full max-w-2xl rounded-2xl border border-foreground/10 bg-background/90 backdrop-blur-xl"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-8">
                <div className="mb-6">
                  <h2 className="mb-2 font-sans text-3xl font-light text-foreground">
                    {selectedTemplate.name}
                  </h2>
                  <p className="font-sans text-sm text-foreground/70">
                    {selectedTemplate.description}
                  </p>
                </div>

                <div className="space-y-6">
                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      您的需求
                    </label>
                    <textarea
                      value={userInput}
                      onChange={(e) => setUserInput(e.target.value)}
                      placeholder="描述您想要的视频内容..."
                      rows={4}
                      className="w-full resize-none rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                    />
                  </div>

                  {selectedTemplate.variables && selectedTemplate.variables.length > 0 && (
                    <div className="space-y-4">
                      <label className="font-mono text-xs text-foreground/80">
                        模板变量
                      </label>
                      {selectedTemplate.variables.map((variable: any) => (
                        <div key={variable.variable_name}>
                          <label className="mb-2 block font-mono text-xs text-foreground/70">
                            {variable.description}
                          </label>
                          <input
                            type="text"
                            value={variables[variable.variable_name] || ''}
                            onChange={(e) => setVariables({
                              ...variables,
                              [variable.variable_name]: e.target.value
                            })}
                            placeholder={variable.default_value}
                            className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-2 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                          />
                        </div>
                      ))}
                    </div>
                  )}

                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      参考图片URL（可选）
                    </label>
                    <input
                      type="text"
                      value={imageUrl}
                      onChange={(e) => setImageUrl(e.target.value)}
                      placeholder="https://example.com/image.jpg"
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                    />
                  </div>

                  <div className="flex gap-3">
                    <button
                      onClick={() => setShowDialog(false)}
                      className="flex-1 rounded-lg border border-foreground/20 bg-background/50 px-6 py-3 font-sans text-sm text-foreground transition-colors hover:bg-background/80"
                    >
                      取消
                    </button>
                    <div className="flex-1">
                      <MagneticButton
                        size="lg"
                        onClick={handleUseTemplate}
                        disabled={generating}
                        className="w-full"
                      >
                        {generating ? (
                          <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            生成中...
                          </>
                        ) : (
                          <>
                            <Sparkles className="mr-2 h-4 w-4" />
                            使用模板
                          </>
                        )}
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
