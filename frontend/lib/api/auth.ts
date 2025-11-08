import { apiClient } from './client';
import { User } from '../types';

export const authApi = {
  async sendCode(email: string): Promise<{ message: string }> {
    return apiClient.post('/api/auth/send-code', { email });
  },

  async verifyCode(email: string, code: string): Promise<{ token: string; user: User }> {
    const response = await apiClient.post<{ token: string; user: User }>(
      '/api/auth/verify-code',
      { email, code }
    );
    apiClient.setToken(response.token);
    return response;
  },

  async register(data: { email: string; password: string; username: string }): Promise<{ message: string; user: User }> {
    return apiClient.post('/api/auth/register', data);
  },

  async passwordLogin(data: { email: string; password: string }): Promise<{ token: string; user: User }> {
    const response = await apiClient.post<{ token: string; user: User }>(
      '/api/auth/login',
      data
    );
    apiClient.setToken(response.token);
    return response;
  },

  logout(): void {
    apiClient.removeToken();
  },

  isAuthenticated(): boolean {
    return !!apiClient.getToken();
  },
};

