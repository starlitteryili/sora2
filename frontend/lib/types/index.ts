export interface User {
  id: number;
  email: string;
  phone?: string; // 保留以兼容旧数据
  created_at: string;
}

export interface Video {
  id: number;
  user_id: number;
  prompt: string;
  reference_image_url?: string;
  aspect_ratio: string;
  duration: number;
  size: string;
  video_url?: string;
  oss_url?: string;
  task_id?: string;
  status: string;
  progress: number;
  failure_reason?: string;
  error_message?: string;
  likes_count: number;
  favorites_count: number;
  comments_count: number;
  created_at: string;
  updated_at: string;
  email?: string;
  phone?: string; // 保留以兼容旧数据
  isLiked?: boolean;
  isFavorited?: boolean;
}

export interface Comment {
  id: number;
  user_id: number;
  video_id: number;
  content: string;
  email?: string;
  phone?: string; // 保留以兼容旧数据
  created_at: string;
  updated_at: string;
}

export interface GenerateVideoParams {
  prompt: string;
  url?: string;
  aspectRatio?: string;
  duration?: number;
  size?: string;
  enableSuperResolve?: boolean; // 是否启用超清（视频超分辨）
}

export interface SoraProgress {
  id: string;
  videoId: number;
  results?: Array<{ url: string }>;
  progress: number;
  status: 'running' | 'succeeded' | 'failed';
  failure_reason?: string;
  error?: string;
  ossUrl?: string;
}

