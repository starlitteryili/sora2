import { apiClient } from './client';
import { User, Video } from '../types';

export const userApi = {
  async getProfile(): Promise<User> {
    return apiClient.get('/api/user/profile');
  },

  async getUserVideos(page: number = 1, limit: number = 20): Promise<{ videos: Video[] }> {
    return apiClient.get(`/api/user/videos?page=${page}&limit=${limit}`);
  },

  async getUserFavorites(page: number = 1, limit: number = 20): Promise<{ videos: Video[] }> {
    return apiClient.get(`/api/user/favorites?page=${page}&limit=${limit}`);
  },

  async changePassword(data: { oldPassword?: string; newPassword: string }): Promise<{ message: string }> {
    return apiClient.post('/api/user/change-password', data);
  },
};

