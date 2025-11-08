'use client'

import { cn } from '@/lib/utils'
import { 
  Play, 
  Download, 
  Share2, 
  RefreshCw, 
  Clock, 
  CheckCircle2,
  Loader2,
  Eye,
  ExternalLink
} from 'lucide-react'

export interface GenerationResult {
  id: string
  taskId: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  prompt: string
  videoUrl?: string
  thumbnail?: string
  progress?: number
  error?: string
  estimatedTime?: number
  startedAt?: Date
  completedAt?: Date
}

interface GenerationPreviewProps {
  results: GenerationResult[]
  onDownload?: (result: GenerationResult) => void
  onPublish?: (result: GenerationResult) => void
  onRegenerate?: (result: GenerationResult) => void
  onPreview?: (result: GenerationResult) => void
  className?: string
}

const statusIcons = {
  pending: Clock,
  processing: Loader2,
  completed: CheckCircle2,
  failed: RefreshCw,
}

const statusLabels = {
  pending: '等待中',
  processing: '生成中',
  completed: '已完成',
  failed: '失败',
}

const statusColors = {
  pending: 'text-yellow-500',
  processing: 'text-blue-500',
  completed: 'text-green-500',
  failed: 'text-red-500',
}

export function GenerationPreview({
  results,
  onDownload,
  onPublish,
  onRegenerate,
  onPreview,
  className
}: GenerationPreviewProps) {
  return (
    <div className={cn('space-y-4', className)}>
      {/* 头部统计 */}
      <div className="flex items-center justify-between pb-4 border-b border-foreground/10">
        <div>
          <h3 className="text-lg font-semibold text-foreground">生成结果</h3>
          <p className="text-sm text-muted-foreground">
            共 {results.length} 个视频 • 
            已完成 {results.filter(r => r.status === 'completed').length} 个
          </p>
        </div>
        
        {/* 总体进度 */}
        {results.some(r => r.status === 'processing') && (
          <div className="flex items-center gap-2 text-sm text-blue-500">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>生成中...</span>
          </div>
        )}
      </div>
      
      {/* 结果列表 */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {results.map((result) => {
          const StatusIcon = statusIcons[result.status]
          const isProcessing = result.status === 'processing'
          const isCompleted = result.status === 'completed'
          const isFailed = result.status === 'failed'
          
          return (
            <div
              key={result.id}
              className={cn(
                'relative rounded-lg border overflow-hidden transition-all',
                isCompleted && 'border-green-500/30 bg-green-500/5',
                isProcessing && 'border-blue-500/30 bg-blue-500/5',
                isFailed && 'border-red-500/30 bg-red-500/5',
                !isCompleted && !isProcessing && !isFailed && 'border-foreground/10 bg-background/50'
              )}
            >
              {/* 缩略图或占位符 */}
              <div className="relative aspect-video bg-muted/50 flex items-center justify-center">
                {result.thumbnail ? (
                  <img
                    src={result.thumbnail}
                    alt="Video thumbnail"
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <Play className="h-12 w-12 text-muted-foreground/30" />
                )}
                
                {/* 状态覆盖层 */}
                <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent flex flex-col justify-end p-4">
                  <div className="flex items-center gap-2 text-white">
                    <StatusIcon 
                      className={cn(
                        'h-4 w-4',
                        isProcessing && 'animate-spin'
                      )} 
                    />
                    <span className="text-sm font-medium">
                      {statusLabels[result.status]}
                    </span>
                  </div>
                  
                  {/* 进度条 */}
                  {isProcessing && result.progress !== undefined && (
                    <div className="mt-2 h-1 bg-white/20 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-white transition-all duration-300"
                        style={{ width: `${result.progress}%` }}
                      />
                    </div>
                  )}
                </div>
              </div>
              
              {/* 内容区域 */}
              <div className="p-4 space-y-3">
                {/* 提示词 */}
                <p className="text-sm text-foreground/80 line-clamp-2">
                  {result.prompt}
                </p>
                
                {/* 错误信息 */}
                {isFailed && result.error && (
                  <div className="text-xs text-red-500 bg-red-500/10 p-2 rounded">
                    {result.error}
                  </div>
                )}
                
                {/* 时间信息 */}
                {result.estimatedTime && isProcessing && (
                  <div className="text-xs text-muted-foreground flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    <span>预计 {Math.ceil(result.estimatedTime / 60)} 分钟</span>
                  </div>
                )}
                
                {/* 操作按钮 */}
                <div className="flex items-center gap-2 pt-2">
                  {isCompleted && (
                    <>
                      {onPreview && (
                        <button
                          onClick={() => onPreview(result)}
                          className="flex-1 bg-primary/10 hover:bg-primary/20 text-primary py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2"
                        >
                          <Eye className="h-4 w-4" />
                          <span>预览</span>
                        </button>
                      )}
                      
                      {onDownload && (
                        <button
                          onClick={() => onDownload(result)}
                          className="flex-1 bg-green-500/10 hover:bg-green-500/20 text-green-600 dark:text-green-400 py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2"
                        >
                          <Download className="h-4 w-4" />
                          <span>下载</span>
                        </button>
                      )}
                      
                      {onPublish && (
                        <button
                          onClick={() => onPublish(result)}
                          className="flex-1 bg-blue-500/10 hover:bg-blue-500/20 text-blue-600 dark:text-blue-400 py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2"
                        >
                          <Share2 className="h-4 w-4" />
                          <span>发布</span>
                        </button>
                      )}
                    </>
                  )}
                  
                  {isFailed && onRegenerate && (
                    <button
                      onClick={() => onRegenerate(result)}
                      className="w-full bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-400 py-2 rounded-lg text-sm font-medium transition-colors flex items-center justify-center gap-2"
                    >
                      <RefreshCw className="h-4 w-4" />
                      <span>重新生成</span>
                    </button>
                  )}
                  
                  {isProcessing && (
                    <div className="w-full text-center text-sm text-muted-foreground py-2">
                      请等待生成完成...
                    </div>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
      
      {/* 空状态 */}
      {results.length === 0 && (
        <div className="text-center py-12 text-muted-foreground">
          <Play className="h-12 w-12 mx-auto mb-3 opacity-30" />
          <p>暂无生成结果</p>
        </div>
      )}
    </div>
  )
}



