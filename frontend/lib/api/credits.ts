import { apiClient } from './client';

export interface Transaction {
  id: number;
  user_id: number;
  type: 'recharge' | 'consume' | 'reward';
  amount: number;
  balance_after: number;
  description: string;
  video_id?: number;
  payment_order_id?: string;
  payment_method?: string;
  payment_status: string;
  created_at: string;
  updated_at: string;
}

export interface RechargeOrder {
  orderId: string;
  amount: number;
  credits: number;
  paymentMethod: string;
  qrCode: string;
  expiredAt: string;
}

export const creditsApi = {
  async getBalance(): Promise<{ balance: number }> {
    return apiClient.get('/api/user/credits/balance');
  },

  async getTransactions(page: number = 1, limit: number = 20): Promise<{ transactions: Transaction[] }> {
    return apiClient.get(`/api/user/credits/transactions?page=${page}&limit=${limit}`);
  },

  async createRechargeOrder(amount: number, paymentMethod: string = 'wechat'): Promise<RechargeOrder> {
    return apiClient.post('/api/user/credits/recharge', { amount, paymentMethod });
  },
};

