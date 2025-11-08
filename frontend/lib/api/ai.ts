import { apiClient } from './client';

interface OptimizePromptResponse {
  success: boolean;
  originalPrompt: string;
  english?: string;  // Qwen返回的英文提示词
  chinese?: string;  // Qwen返回的中文提示词
  optimizedPrompt?: string;  // 兼容旧版
  source: string;
  error?: string;
}

export interface OptimizedPrompt {
  english: string;   // 英文提示词（发给Sora）
  chinese: string;   // 中文提示词（用户查看）
  original: string;  // 原始输入
}

/**
 * AI优化提示词
 */
export const optimizePrompt = async (
  prompt: string, 
  imageUrl?: string,
  videoType?: string,
  duration?: number,
  aspectRatio?: string
): Promise<OptimizedPrompt> => {
  const response = await apiClient.post<OptimizePromptResponse>('/api/ai/optimize-prompt', {
    prompt,
    imageUrl,
    videoType,
    duration: duration || 15,
    aspectRatio: aspectRatio || '9:16',
  });

  if (!response.success) {
    throw new Error(response.error || 'AI优化失败');
  }

  // 新的Qwen格式
  if (response.english && response.chinese) {
    return {
      english: response.english,
      chinese: response.chinese,
      original: prompt,
    };
  }

  // 兼容旧格式
  const optimized = response.optimizedPrompt || prompt;
  return {
    english: optimized,
    chinese: optimized,
    original: prompt,
  };
};

export default {
  optimizePrompt,
};

