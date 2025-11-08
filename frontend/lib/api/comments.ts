import { apiClient } from './client';
import { Comment } from '../types';

export const commentsApi = {
  async getComments(videoId: number, page: number = 1, limit: number = 20): Promise<{ comments: Comment[] }> {
    return apiClient.get(`/api/videos/${videoId}/comments?page=${page}&limit=${limit}`);
  },

  async createComment(videoId: number, content: string): Promise<{ comment: Comment }> {
    return apiClient.post(`/api/videos/${videoId}/comments`, { content });
  },

  async deleteComment(commentId: number): Promise<{ message: string }> {
    return apiClient.delete(`/api/comments/${commentId}`);
  },
};

