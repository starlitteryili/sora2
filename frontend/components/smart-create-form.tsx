'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { Loader2, Sparkles, Upload, ImagePlus, Wand2, Gift } from 'lucide-react'
import { generationApi, type GenerationMode, type ProgressEvent } from '@/lib/api/generation'
import { uploadImage } from '@/lib/api/upload'
import { toast } from '@/hooks/use-toast'
import { creditsApi } from '@/lib/api/credits'

export function SmartCreateForm() {
  const [mode, setMode] = useState<GenerationMode>('t2v')
  const [prompt, setPrompt] = useState('')
  const [imageUrl, setImageUrl] = useState('')
  const [imageFile, setImageFile] = useState<File | null>(null)
  const [aspectRatio, setAspectRatio] = useState('9:16')
  const [autoOptimize, setAutoOptimize] = useState(true)
  const [useFreeTrial, setUseFreeTrial] = useState(false)
  
  const [uploadingImage, setUploadingImage] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [progress, setProgress] = useState<ProgressEvent | null>(null)
  const [generatedVideoUrl, setGeneratedVideoUrl] = useState<string | null>(null)
  
  const [balance, setBalance] = useState(0)
  const [freeQuota, setFreeQuota] = useState(0)

  useEffect(() => {
    loadUserInfo()
  }, [])

  const loadUserInfo = async () => {
    try {
      const [balanceRes, quotaRes] = await Promise.all([
        creditsApi.getBalance(),
        generationApi.getFreeQuota()
      ])
      setBalance(balanceRes.balance)
      setFreeQuota(quotaRes.freeQuota)
    } catch (error) {
      console.error('加载用户信息失败:', error)
    }
  }

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (!file.type.startsWith('image/')) {
      toast({ title: '错误', description: '请上传图片文件', variant: 'destructive' })
      return
    }

    if (file.size > 10 * 1024 * 1024) {
      toast({ title: '错误', description: '图片大小不能超过10MB', variant: 'destructive' })
      return
    }

    setUploadingImage(true)
    try {
      const result = await uploadImage(file)
      setImageUrl(result.url)
      setImageFile(file)
      toast({ title: '✅ 图片上传成功' })
    } catch (error) {
      toast({ title: '错误', description: '图片上传失败', variant: 'destructive' })
    } finally {
      setUploadingImage(false)
    }
  }

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast({ title: '错误', description: '请输入提示词', variant: 'destructive' })
      return
    }

    if (mode === 'i2v' && !imageUrl) {
      toast({ title: '错误', description: 'I2V模式需要上传参考图片', variant: 'destructive' })
      return
    }

    setGenerating(true)
    setProgress(null)
    setGeneratedVideoUrl(null)

    try {
      await generationApi.generateVideo(
        {
          prompt,
          mode,
          url: imageUrl || undefined,
          aspectRatio,
          duration: 15,
          size: 'large',
          useFreeTrial,
          autoOptimize
        },
        (event) => {
          setProgress(event)
          
          if (event.type === 'succeeded' && event.results?.[0]?.url) {
            setGeneratedVideoUrl(event.results[0].url)
            toast({ title: '🎉 视频生成成功！' })
            loadUserInfo() // 刷新余额
          } else if (event.type === 'failed' || event.type === 'error') {
            toast({ 
              title: '生成失败', 
              description: event.error || '视频生成失败',
              variant: 'destructive' 
            })
          }
        }
      )
    } catch (error: any) {
      toast({ 
        title: '错误', 
        description: error.message || '生成视频失败',
        variant: 'destructive' 
      })
    } finally {
      setGenerating(false)
    }
  }

  const getModeDescription = (m: GenerationMode) => {
    switch (m) {
      case 't2v':
        return {
          title: '📝 模式A: 文本生成视频 (T2V)',
          description: '纯文本描述生成视频，适合想象力丰富的创作'
        }
      case 'i2v':
        return {
          title: '🖼️ 模式B: 图+文生成视频 (I2V)',
          description: '基于参考图片和文字描述生成视频，更精准可控'
        }
      case 't2i2v':
        return {
          title: '🎨 模式C: 先图后视频 (T2I2V)',
          description: 'AI先生成高保真图片，再转为视频，适合高质量需求'
        }
    }
  }

  return (
    <div className="space-y-6">
      {/* 用户信息 */}
      <Card className="p-4 bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-950 dark:to-pink-950">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div>
              <div className="text-sm text-muted-foreground">积分余额</div>
              <div className="text-2xl font-bold">{balance}</div>
            </div>
            {freeQuota > 0 && (
              <div>
                <div className="text-sm text-muted-foreground flex items-center gap-1">
                  <Gift className="w-4 h-4" />
                  免费次数
                </div>
                <div className="text-2xl font-bold text-green-600">{freeQuota}</div>
              </div>
            )}
          </div>
          <div className="text-sm text-muted-foreground">
            单次消耗: 19 积分
          </div>
        </div>
      </Card>

      {/* 模式选择 */}
      <Card className="p-6">
        <Tabs value={mode} onValueChange={(v) => setMode(v as GenerationMode)}>
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="t2v">T2V</TabsTrigger>
            <TabsTrigger value="i2v">I2V</TabsTrigger>
            <TabsTrigger value="t2i2v">T2I2V</TabsTrigger>
          </TabsList>

          {/* 模式说明 */}
          <div className="mt-4 p-4 bg-blue-50 dark:bg-blue-950 rounded-lg border border-blue-200 dark:border-blue-800">
            <h3 className="font-semibold text-blue-900 dark:text-blue-100">
              {getModeDescription(mode).title}
            </h3>
            <p className="text-sm text-blue-700 dark:text-blue-300 mt-1">
              {getModeDescription(mode).description}
            </p>
          </div>

          {/* 通用内容 */}
          <div className="mt-6 space-y-4">
            {/* 提示词 */}
            <div>
              <Label>提示词</Label>
              <Textarea
                placeholder={
                  mode === 't2v' ? '描述你想要的视频，例如：一只可爱的小猫在草地上玩耍' :
                  mode === 'i2v' ? '描述图片如何动起来，例如：让它动起来，轻轻摇摆' :
                  '描述你想要的场景，例如：未来感的科技办公室'
                }
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                rows={4}
              />
            </div>

            {/* 图片上传（I2V模式必须，T2I2V不需要） */}
            {mode === 'i2v' && (
              <div>
                <Label>参考图片 *</Label>
                <div className="mt-2">
                  <Input
                    type="file"
                    accept="image/*"
                    onChange={handleImageUpload}
                    disabled={uploadingImage}
                  />
                  {imageUrl && (
                    <div className="mt-2">
                      <img src={imageUrl} alt="参考图片" className="max-h-40 rounded" />
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* 视频比例 */}
            <div>
              <Label>视频比例</Label>
              <Select value={aspectRatio} onValueChange={setAspectRatio}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="9:16">9:16 (竖屏)</SelectItem>
                  <SelectItem value="16:9">16:9 (横屏)</SelectItem>
                  <SelectItem value="1:1">1:1 (正方形)</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* 高级选项 */}
            <div className="space-y-3 pt-2 border-t">
              <div className="flex items-center justify-between">
                <div>
                  <Label>Qwen多模态智能优化</Label>
                  <p className="text-xs text-muted-foreground">
                    {mode === 'i2v' ? 'AI基于图片生成专属提示词' : 'AI自动优化提示词'}
                  </p>
                </div>
                <Switch checked={autoOptimize} onCheckedChange={setAutoOptimize} />
              </div>

              {freeQuota > 0 && (
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="flex items-center gap-1">
                      <Gift className="w-4 h-4 text-green-600" />
                      使用免费次数
                    </Label>
                    <p className="text-xs text-muted-foreground">剩余 {freeQuota} 次</p>
                  </div>
                  <Switch checked={useFreeTrial} onCheckedChange={setUseFreeTrial} />
                </div>
              )}
            </div>

            {/* 生成按钮 */}
            <Button
              onClick={handleGenerate}
              disabled={generating || uploadingImage}
              className="w-full"
              size="lg"
            >
              {generating ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  生成中...
                </>
              ) : (
                <>
                  <Sparkles className="mr-2 h-4 w-4" />
                  开始生成
                </>
              )}
            </Button>
          </div>
        </Tabs>
      </Card>

      {/* 生成进度 */}
      {progress && (
        <Card className="p-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold">生成进度</h3>
              <Badge variant={progress.status === 'succeeded' ? 'success' : 'default'}>
                {progress.status}
              </Badge>
            </div>
            <Progress value={progress.progress} className="h-2" />
            <p className="text-sm text-muted-foreground">{progress.message}</p>
          </div>
        </Card>
      )}

      {/* 生成结果 */}
      {generatedVideoUrl && (
        <Card className="p-6">
          <h3 className="font-semibold mb-4">生成成功 🎉</h3>
          <video
            src={generatedVideoUrl}
            controls
            className="w-full rounded-lg"
          />
        </Card>
      )}
    </div>
  )
}

