'use client'

import { cn } from '@/lib/utils'
import { CheckCircle2, Clock, Loader2, XCircle, Circle } from 'lucide-react'

export interface WorkflowNode {
  id: string
  name: string
  label: string
  status: 'pending' | 'running' | 'completed' | 'error' | 'skipped'
  message?: string
  startTime?: Date
  endTime?: Date
}

interface WorkflowVisualizerProps {
  nodes: WorkflowNode[]
  className?: string
}

const nodeIcons = {
  pending: Circle,
  running: Loader2,
  completed: CheckCircle2,
  error: XCircle,
  skipped: Circle,
}

const nodeColors = {
  pending: 'text-muted-foreground/40',
  running: 'text-blue-500',
  completed: 'text-green-500',
  error: 'text-red-500',
  skipped: 'text-muted-foreground/30',
}

const nodeBgColors = {
  pending: 'bg-muted/20',
  running: 'bg-blue-500/10 border-blue-500/30',
  completed: 'bg-green-500/10 border-green-500/30',
  error: 'bg-red-500/10 border-red-500/30',
  skipped: 'bg-muted/10',
}

export function WorkflowVisualizer({ nodes, className }: WorkflowVisualizerProps) {
  return (
    <div className={cn('space-y-3', className)}>
      {nodes.map((node, index) => {
        const Icon = nodeIcons[node.status]
        const isRunning = node.status === 'running'
        
        return (
          <div key={node.id} className="relative">
            {/* 连接线 */}
            {index < nodes.length - 1 && (
              <div
                className={cn(
                  'absolute left-[19px] top-[44px] w-0.5 h-6',
                  node.status === 'completed'
                    ? 'bg-green-500/30'
                    : node.status === 'error'
                    ? 'bg-red-500/30'
                    : 'bg-muted-foreground/20'
                )}
              />
            )}
            
            {/* 节点卡片 */}
            <div
              className={cn(
                'flex items-start gap-3 p-3 rounded-lg border transition-all duration-300',
                nodeBgColors[node.status],
                isRunning && 'shadow-lg scale-[1.02]',
                'hover:shadow-md'
              )}
            >
              {/* 图标 */}
              <div
                className={cn(
                  'flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center',
                  node.status === 'completed' && 'bg-green-500/20',
                  node.status === 'running' && 'bg-blue-500/20',
                  node.status === 'error' && 'bg-red-500/20',
                  node.status === 'pending' && 'bg-muted/30',
                  node.status === 'skipped' && 'bg-muted/20'
                )}
              >
                <Icon
                  className={cn(
                    'h-5 w-5',
                    nodeColors[node.status],
                    isRunning && 'animate-spin'
                  )}
                />
              </div>
              
              {/* 内容 */}
              <div className="flex-1 min-w-0 space-y-1">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="font-medium text-sm text-foreground">
                    {node.label}
                  </h3>
                  
                  {/* 状态标签 */}
                  <span
                    className={cn(
                      'text-xs px-2 py-0.5 rounded-full',
                      node.status === 'pending' && 'bg-muted/50 text-muted-foreground',
                      node.status === 'running' && 'bg-blue-500/20 text-blue-600 dark:text-blue-400',
                      node.status === 'completed' && 'bg-green-500/20 text-green-600 dark:text-green-400',
                      node.status === 'error' && 'bg-red-500/20 text-red-600 dark:text-red-400',
                      node.status === 'skipped' && 'bg-muted/30 text-muted-foreground/70'
                    )}
                  >
                    {node.status === 'pending' && '等待中'}
                    {node.status === 'running' && '执行中'}
                    {node.status === 'completed' && '已完成'}
                    {node.status === 'error' && '失败'}
                    {node.status === 'skipped' && '已跳过'}
                  </span>
                </div>
                
                {/* 消息 */}
                {node.message && (
                  <p className="text-xs text-muted-foreground line-clamp-2">
                    {node.message}
                  </p>
                )}
                
                {/* 时间信息 */}
                {(node.startTime || node.endTime) && (
                  <div className="flex items-center gap-2 text-xs text-muted-foreground/70">
                    {node.startTime && (
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {node.startTime.toLocaleTimeString('zh-CN', {
                          hour: '2-digit',
                          minute: '2-digit',
                          second: '2-digit',
                        })}
                      </span>
                    )}
                    {node.endTime && node.startTime && (
                      <span className="text-muted-foreground/50">
                        • {Math.round((node.endTime.getTime() - node.startTime.getTime()) / 1000)}s
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}



