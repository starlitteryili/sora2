import { apiClient } from './client';

export interface KeyframeImageProgress {
  status: 'running' | 'succeeded' | 'failed';
  imageUrl?: string;
  error?: string;
  message?: string;
}

/**
 * T2I2V 流程 - 第1步：生成高清关键帧图片
 */
export async function generateKeyframeImage(
  prompt: string,
  aspectRatio: string,
  onProgress: (data: KeyframeImageProgress) => void
): Promise<string> {
  try {
    console.log('🎨 开始生成高清关键帧...');
    console.log('📝 提示词:', prompt.substring(0, 50) + '...');
    console.log('📐 视频比例:', aspectRatio);

    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/images/generate/keyframe`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
      },
      body: JSON.stringify({ prompt, aspectRatio }),
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('无法读取响应流');
    }

    const decoder = new TextDecoder();
    let buffer = '';
    let imageUrl = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (!line.trim() || !line.startsWith('data: ')) continue;

        const jsonStr = line.replace(/^data: /, '').trim();
        if (!jsonStr) continue;

        try {
          const data: KeyframeImageProgress = JSON.parse(jsonStr);
          console.log('📊 关键帧进度:', data);
          
          onProgress(data);

          if (data.status === 'succeeded' && data.imageUrl) {
            imageUrl = data.imageUrl;
          }

          if (data.status === 'failed') {
            throw new Error(data.error || '关键帧生成失败');
          }
        } catch (parseError) {
          console.warn('解析进度数据失败:', parseError);
        }
      }
    }

    if (!imageUrl) {
      throw new Error('未获取到图片URL');
    }

    console.log('✅ 关键帧生成成功:', imageUrl);
    return imageUrl;
  } catch (error: any) {
    console.error('❌ 关键帧生成失败:', error);
    throw error;
  }
}

/**
 * 直接生成单张高清图片（不用于视频）
 */
export async function generateImage(prompt: string, size: string = '2:3'): Promise<string> {
  try {
    const response = await apiClient.post('/api/images/generate', {
      prompt,
      size,
    });

    if (!response.imageUrl) {
      throw new Error('未获取到图片URL');
    }

    return response.imageUrl;
  } catch (error: any) {
    console.error('图片生成失败:', error);
    throw error;
  }
}

