import { apiClient } from './client';
import { Video, GenerateVideoParams, SoraProgress } from '../types';

export const videosApi = {
  async generateVideo(
    params: GenerateVideoParams,
    onProgress: (progress: SoraProgress) => void
  ): Promise<void> {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3001'}/api/videos/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${apiClient.getToken()}`,
        },
        body: JSON.stringify(params),
      });

      if (!response.ok) {
        // 特殊处理积分不足的情况（402 Payment Required）
        if (response.status === 402) {
          const errorData = await response.json();
          const errorMsg = `积分不足，当前${errorData.current || 0}积分，需要${errorData.required || 240}积分。请前往充值页面充值！`;
          throw new Error(errorMsg);
        }
        
        const error = await response.text();
        throw new Error(`Failed to generate video: ${error}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('No response body');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            // 处理剩余的缓冲区数据
            if (buffer.trim()) {
              const lines = buffer.split('\n');
              for (const line of lines) {
                if (line.startsWith('data: ')) {
                  const data = line.substring(6);
                  try {
                    const progress = JSON.parse(data) as SoraProgress;
                    onProgress(progress);
                  } catch (e) {
                    console.error('Failed to parse final progress:', data);
                  }
                }
              }
            }
            console.log('✅ SSE 连接正常关闭');
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.substring(6);
              try {
                const progress = JSON.parse(data) as SoraProgress;
                console.log(`📊 前端收到进度: ${progress.progress}% - 状态: ${progress.status}`);
                onProgress(progress);
              } catch (e) {
                console.error('Failed to parse progress:', data, e);
              }
            }
          }
        }
      } catch (error) {
        console.error('❌ SSE 读取错误:', error);
        // 不抛出错误，因为可能已经成功接收了进度数据
        // 让上层根据最后的进度状态判断是否成功
      } finally {
        reader.releaseLock();
      }
    } catch (error) {
      console.error('❌ 视频生成请求失败:', error);
      throw error;
    }
  },

  async getVideos(page: number = 1, limit: number = 20): Promise<{ videos: Video[] }> {
    return apiClient.get(`/api/videos?page=${page}&limit=${limit}`);
  },

  async getVideoById(id: number): Promise<Video> {
    return apiClient.get(`/api/videos/${id}`);
  },

  async deleteVideo(id: number): Promise<{ message: string }> {
    return apiClient.delete(`/api/videos/${id}`);
  },

  async toggleLike(videoId: number): Promise<{ isLiked: boolean }> {
    return apiClient.post(`/api/videos/${videoId}/like`);
  },

  async toggleFavorite(videoId: number): Promise<{ isFavorited: boolean }> {
    return apiClient.post(`/api/videos/${videoId}/favorite`);
  },

  async uploadUserVideo(videoUrl: string, prompt: string): Promise<{ videoId: number }> {
    return apiClient.post('/api/videos/upload', { videoUrl, prompt });
  },

  async publishToCommunity(videoIds: number[]): Promise<{ count: number }> {
    return apiClient.post('/api/videos/publish/community', { videoIds });
  },

  async unpublishFromCommunity(videoIds: number[]): Promise<{ count: number }> {
    return apiClient.post('/api/videos/unpublish/community', { videoIds });
  },
};

