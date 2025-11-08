/**
 * 视频生成API（支持3种模式）
 */
import { apiClient } from './client'

export type GenerationMode = 't2v' | 'i2v' | 't2i2v'

export interface GenerateVideoOptions {
  prompt: string
  mode: GenerationMode
  url?: string
  aspectRatio?: string
  duration?: number
  size?: string
  useFreeTrial?: boolean
  autoOptimize?: boolean
}

export interface ProgressEvent {
  type: 'init' | 'progress' | 'succeeded' | 'failed' | 'error'
  status: string
  progress: number
  message: string
  videoId?: number
  results?: any[]
  error?: string
}

export const generationApi = {
  /**
   * 生成视频（SSE流式）
   */
  async generateVideo(
    options: GenerateVideoOptions,
    onProgress: (event: ProgressEvent) => void
  ): Promise<void> {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3001'}/api/videos/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`
      },
      body: JSON.stringify(options)
    })

    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail || '生成视频失败')
    }

    const reader = response.body?.getReader()
    if (!reader) throw new Error('无法读取响应流')

    const decoder = new TextDecoder()
    
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              onProgress(data)
            } catch (e) {
              console.error('解析SSE数据失败:', e)
            }
          }
        }
      }
    } finally {
      reader.releaseLock()
    }
  },

  /**
   * 获取免费次数
   */
  async getFreeQuota(): Promise<{ freeQuota: number }> {
    return await apiClient.get('/api/user/free-quota')
  }
}

