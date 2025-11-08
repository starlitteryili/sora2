import { useState, useEffect, useCallback } from 'react';
import { SoraProgress } from '@/lib/types';

interface GenerateState {
  prompt: string;
  imageUrl: string;
  aspectRatio: string;
  duration: number;
  size: string;
  generatedVideoUrl: string | null;
  videoId: string | null;
  progress: SoraProgress | null;
  generating: boolean;
  lastUpdated: number;
}

const STORAGE_KEY = 'generate_page_state';
const MAX_AGE = 24 * 60 * 60 * 1000; // 24小时过期

/**
 * 生成页面状态持久化 Hook
 */
export function useGenerateState() {
  const [state, setState] = useState<GenerateState>({
    prompt: '',
    imageUrl: '',
    aspectRatio: '9:16',
    duration: 10,
    size: 'large', // 默认高清
    generatedVideoUrl: null,
    videoId: null,
    progress: null,
    generating: false,
    lastUpdated: Date.now(),
  });

  const [isRestored, setIsRestored] = useState(false);

  // 从 localStorage 恢复状态
  useEffect(() => {
    try {
      const savedState = localStorage.getItem(STORAGE_KEY);
      if (savedState) {
        const parsed: GenerateState = JSON.parse(savedState);
        
        // 检查是否过期
        const age = Date.now() - parsed.lastUpdated;
        if (age < MAX_AGE) {
          console.log('📦 恢复上次生成状态:', {
            videoId: parsed.videoId,
            hasVideo: !!parsed.generatedVideoUrl,
            wasGenerating: parsed.generating,
          });
          
          // 如果之前正在生成，重置 generating 状态
          setState({
            ...parsed,
            generating: false, // 重置生成状态，避免卡死
          });
        } else {
          console.log('⏰ 上次状态已过期，使用默认状态');
          localStorage.removeItem(STORAGE_KEY);
        }
      }
    } catch (error) {
      console.error('恢复状态失败:', error);
    } finally {
      setIsRestored(true);
    }
  }, []);

  // 保存状态到 localStorage
  const saveState = useCallback((newState: Partial<GenerateState>) => {
    setState(prev => {
      const updated = {
        ...prev,
        ...newState,
        lastUpdated: Date.now(),
      };
      
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
      } catch (error) {
        console.error('保存状态失败:', error);
      }
      
      return updated;
    });
  }, []);

  // 更新单个字段
  const updateField = useCallback(<K extends keyof GenerateState>(
    key: K,
    value: GenerateState[K]
  ) => {
    saveState({ [key]: value } as Partial<GenerateState>);
  }, [saveState]);

  // 批量更新
  const updateFields = useCallback((updates: Partial<GenerateState>) => {
    saveState(updates);
  }, [saveState]);

  // 清空状态
  const clearState = useCallback(() => {
    const defaultState: GenerateState = {
      prompt: '',
      imageUrl: '',
      aspectRatio: '9:16',
      duration: 10,
      size: 'large',
      generatedVideoUrl: null,
      videoId: null,
      progress: null,
      generating: false,
      lastUpdated: Date.now(),
    };
    setState(defaultState);
    localStorage.removeItem(STORAGE_KEY);
  }, []);

  return {
    state,
    isRestored,
    updateField,
    updateFields,
    clearState,
    saveState,
  };
}

