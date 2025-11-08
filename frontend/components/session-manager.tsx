'use client'

import { useState } from 'react'
import { cn } from '@/lib/utils'
import { 
  Plus, 
  MessageSquare, 
  Trash2, 
  Clock, 
  ChevronRight,
  Loader2 
} from 'lucide-react'

export interface ChatSession {
  id: string
  title: string
  stage: string
  lastMessage: string
  updatedAt: Date
  messageCount: number
}

interface SessionManagerProps {
  sessions: ChatSession[]
  currentSessionId?: string
  onSelectSession: (sessionId: string) => void
  onNewSession: () => void
  onDeleteSession: (sessionId: string) => void
  loading?: boolean
  className?: string
}

const stageLabels: Record<string, { label: string; color: string }> = {
  collect: { label: '收集需求', color: 'text-blue-500' },
  confirm_requirements: { label: '确认需求', color: 'text-yellow-500' },
  confirm_prompts: { label: '确认提示词', color: 'text-purple-500' },
  generating: { label: '生成中', color: 'text-green-500' },
  completed: { label: '已完成', color: 'text-gray-500' },
}

export function SessionManager({
  sessions,
  currentSessionId,
  onSelectSession,
  onNewSession,
  onDeleteSession,
  loading,
  className
}: SessionManagerProps) {
  const [hoveredId, setHoveredId] = useState<string | null>(null)
  
  return (
    <div className={cn('flex flex-col h-full bg-background/50 border-r border-foreground/10', className)}>
      {/* 头部 */}
      <div className="p-4 border-b border-foreground/10">
        <button
          onClick={onNewSession}
          disabled={loading}
          className="w-full bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white rounded-lg px-4 py-2.5 flex items-center justify-center gap-2 transition-all hover:shadow-lg disabled:opacity-50"
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>处理中...</span>
            </>
          ) : (
            <>
              <Plus className="h-4 w-4" />
              <span>新建会话</span>
            </>
          )}
        </button>
      </div>
      
      {/* 会话列表 */}
      <div className="flex-1 overflow-y-auto p-2 space-y-2">
        {sessions.length === 0 ? (
          <div className="text-center text-muted-foreground text-sm py-8">
            <MessageSquare className="h-8 w-8 mx-auto mb-2 opacity-30" />
            <p>暂无会话</p>
          </div>
        ) : (
          sessions.map((session) => {
            const isActive = session.id === currentSessionId
            const isHovered = hoveredId === session.id
            const stageInfo = stageLabels[session.stage] || { label: session.stage, color: 'text-gray-500' }
            
            return (
              <div
                key={session.id}
                onMouseEnter={() => setHoveredId(session.id)}
                onMouseLeave={() => setHoveredId(null)}
                onClick={() => onSelectSession(session.id)}
                className={cn(
                  'relative p-3 rounded-lg cursor-pointer transition-all group',
                  isActive 
                    ? 'bg-primary/10 border-2 border-primary/30' 
                    : 'bg-background/50 border border-foreground/10 hover:bg-background/80'
                )}
              >
                {/* 标题 */}
                <div className="flex items-start justify-between gap-2 mb-2">
                  <h3 className={cn(
                    'font-medium text-sm line-clamp-2 flex-1',
                    isActive ? 'text-foreground' : 'text-foreground/80'
                  )}>
                    {session.title || '新会话'}
                  </h3>
                  
                  {/* 删除按钮 */}
                  {isHovered && !isActive && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        onDeleteSession(session.id)
                      }}
                      className="text-red-500 hover:text-red-600 p-1 rounded hover:bg-red-500/10 transition-colors"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  )}
                  
                  {isActive && (
                    <ChevronRight className="h-4 w-4 text-primary" />
                  )}
                </div>
                
                {/* 最后消息 */}
                <p className="text-xs text-muted-foreground line-clamp-2 mb-2">
                  {session.lastMessage}
                </p>
                
                {/* 元信息 */}
                <div className="flex items-center justify-between text-xs">
                  <span className={cn('font-medium', stageInfo.color)}>
                    {stageInfo.label}
                  </span>
                  
                  <div className="flex items-center gap-1 text-muted-foreground/70">
                    <Clock className="h-3 w-3" />
                    <span>
                      {formatTime(session.updatedAt)}
                    </span>
                  </div>
                </div>
                
                {/* 消息数 */}
                <div className="absolute top-2 right-2 text-xs bg-foreground/10 text-foreground/70 px-1.5 py-0.5 rounded-full">
                  {session.messageCount}
                </div>
              </div>
            )
          })
        )}
      </div>
    </div>
  )
}

function formatTime(date: Date): string {
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  return date.toLocaleDateString('zh-CN', {
    month: '2-digit',
    day: '2-digit'
  })
}



