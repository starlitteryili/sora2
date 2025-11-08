/**
 * 支付 API
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3001'

export interface PaymentPackage {
  id: number
  name: string
  credits: number
  amount: number
  original_amount: number
  discount: string
  description: string
  popular: boolean
}

export interface CreateOrderRequest {
  amount: number
  credits: number
  payment_method?: string
}

export interface CreateOrderResponse {
  success: boolean
  order_no: string
  amount: number
  credits: number
  payment_url: string
  message?: string
}

export const paymentApi = {
  /**
   * 获取充值套餐列表
   */
  async getPackages(): Promise<PaymentPackage[]> {
    const response = await fetch(`${API_URL}/api/payment/packages`)
    const data = await response.json()
    
    if (!data.success) {
      throw new Error(data.message || '获取套餐失败')
    }
    
    return data.packages
  },

  /**
   * 创建支付订单
   */
  async createOrder(request: CreateOrderRequest): Promise<CreateOrderResponse> {
    const token = localStorage.getItem('token')
    
    const response = await fetch(`${API_URL}/api/payment/create-order`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(request)
    })
    
    const data = await response.json()
    
    if (!response.ok || !data.success) {
      throw new Error(data.detail || data.message || '创建订单失败')
    }
    
    return data
  },

  /**
   * 查询订单状态
   */
  async queryOrder(orderNo: string): Promise<any> {
    const token = localStorage.getItem('token')
    
    const response = await fetch(`${API_URL}/api/payment/query/${orderNo}`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    const data = await response.json()
    
    if (!data.success) {
      throw new Error(data.message || '查询订单失败')
    }
    
    return data.order
  }
}

