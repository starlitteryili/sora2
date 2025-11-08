'use client'

import { AppLayout } from '@/components/app-layout'
import { useAuth } from '@/store/AuthContext'
import { useRouter } from 'next/navigation'
import { useToast } from '@/hooks/use-toast'
import { useState, useEffect } from 'react'
import { paymentApi, PaymentPackage } from '@/lib/api/payment'
import { creditsApi } from '@/lib/api/credits'
import { 
  Zap, 
  Check, 
  Loader2, 
  Sparkles, 
  Crown,
  TrendingUp,
  Shield,
  Gift
} from 'lucide-react'
import { cn } from '@/lib/utils'

export default function PaymentPage() {
  const router = useRouter()
  const { user, loading: authLoading } = useAuth()
  const { toast } = useToast()
  
  const [packages, setPackages] = useState<PaymentPackage[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedPackage, setSelectedPackage] = useState<PaymentPackage | null>(null)
  const [processing, setProcessing] = useState(false)
  const [balance, setBalance] = useState(0)

  useEffect(() => {
    if (!authLoading && !user) {
      toast({
        title: '需要登录',
        description: '请先登录后进行充值',
        variant: 'destructive'
      })
      router.push('/login')
      return
    }

    loadData()
  }, [user, authLoading])

  const loadData = async () => {
    try {
      setLoading(true)
      const [packagesData, balanceData] = await Promise.all([
        paymentApi.getPackages(),
        creditsApi.getBalance()
      ])
      setPackages(packagesData)
      setBalance(balanceData.balance)
    } catch (error) {
      console.error('加载数据失败:', error)
      toast({
        title: '加载失败',
        description: '无法加载充值套餐',
        variant: 'destructive'
      })
    } finally {
      setLoading(false)
    }
  }

  const handlePurchase = async (pkg: PaymentPackage) => {
    if (!user) return
    
    setSelectedPackage(pkg)
    setProcessing(true)

    try {
      // 创建订单
      const result = await paymentApi.createOrder({
        amount: pkg.amount,
        credits: pkg.credits,
        payment_method: 'alipay'
      })

      toast({
        title: '订单创建成功',
        description: '正在跳转到支付页面...'
      })

      // 跳转到支付宝支付页面
      window.location.href = result.payment_url

    } catch (error: any) {
      console.error('创建订单失败:', error)
      toast({
        title: '创建订单失败',
        description: error.message || '请稍后重试',
        variant: 'destructive'
      })
    } finally {
      setProcessing(false)
    }
  }

  if (authLoading || loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    )
  }

  return (
    <AppLayout>
      <div className="min-h-screen bg-gradient-to-b from-background to-muted/20">
        <div className="container mx-auto max-w-7xl px-6 py-12">
          {/* 头部 */}
          <div className="text-center mb-12">
            <div className="inline-flex items-center gap-2 bg-primary/10 text-primary px-4 py-2 rounded-full mb-4">
              <Zap className="h-4 w-4" />
              <span className="text-sm font-medium">积分充值</span>
            </div>
            
            <h1 className="text-4xl md:text-5xl font-bold text-foreground mb-4">
              选择适合您的套餐
            </h1>
            
            <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
              充值积分，解锁更多创作可能。限时优惠，越多越划算
            </p>

            {/* 当前积分 */}
            <div className="mt-6 inline-flex items-center gap-2 bg-card border border-border rounded-xl px-6 py-3">
              <Sparkles className="h-5 w-5 text-primary" />
              <span className="text-sm text-muted-foreground">当前积分：</span>
              <span className="text-xl font-bold text-foreground">{balance.toLocaleString()}</span>
            </div>
          </div>

          {/* 套餐列表 */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
            {packages.map((pkg) => (
              <div
                key={pkg.id}
                className={cn(
                  "relative rounded-2xl border-2 bg-card p-6 transition-all duration-200 hover:shadow-xl",
                  pkg.popular 
                    ? "border-primary shadow-lg scale-105" 
                    : "border-border hover:border-primary/50"
                )}
              >
                {/* 热门标签 */}
                {pkg.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <div className="bg-gradient-to-r from-[#e19136] to-[#d4822f] text-white px-4 py-1 rounded-full text-sm font-medium flex items-center gap-1">
                      <Crown className="h-3.5 w-3.5" />
                      <span>最受欢迎</span>
                    </div>
                  </div>
                )}

                <div className="text-center">
                  {/* 套餐名称 */}
                  <h3 className="text-xl font-bold text-foreground mb-2">
                    {pkg.name}
                  </h3>
                  
                  {/* 描述 */}
                  <p className="text-sm text-muted-foreground mb-4">
                    {pkg.description}
                  </p>

                  {/* 积分数量 */}
                  <div className="mb-4">
                    <div className="inline-flex items-baseline gap-2">
                      <span className="text-5xl font-bold text-foreground">
                        {(pkg.credits / 1000).toFixed(pkg.credits >= 1000 ? 1 : 0)}
                        {pkg.credits >= 1000 ? 'K' : ''}
                      </span>
                      <span className="text-lg text-muted-foreground">积分</span>
                    </div>
                  </div>

                  {/* 价格 */}
                  <div className="mb-6">
                    <div className="flex items-center justify-center gap-2 mb-1">
                      <span className="text-3xl font-bold text-foreground">
                        ¥{pkg.amount}
                      </span>
                      <span className="text-sm text-muted-foreground line-through">
                        ¥{pkg.original_amount}
                      </span>
                    </div>
                    <div className="inline-block bg-red-500/10 text-red-600 dark:text-red-400 px-3 py-1 rounded-full text-sm font-medium">
                      {pkg.discount}
                    </div>
                  </div>

                  {/* 购买按钮 */}
                  <button
                    onClick={() => handlePurchase(pkg)}
                    disabled={processing && selectedPackage?.id === pkg.id}
                    className={cn(
                      "w-full py-3 rounded-xl font-medium transition-all",
                      pkg.popular
                        ? "bg-gradient-to-r from-[#e19136] to-[#d4822f] hover:from-[#d4822f] hover:to-[#c67329] text-white shadow-lg hover:shadow-xl"
                        : "bg-primary hover:bg-primary/90 text-primary-foreground",
                      processing && selectedPackage?.id === pkg.id && "opacity-50 cursor-not-allowed"
                    )}
                  >
                    {processing && selectedPackage?.id === pkg.id ? (
                      <span className="flex items-center justify-center gap-2">
                        <Loader2 className="h-4 w-4 animate-spin" />
                        处理中...
                      </span>
                    ) : (
                      '立即购买'
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* 优势介绍 */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-card border border-border rounded-xl p-6 text-center">
              <div className="w-12 h-12 bg-emerald-500/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Shield className="h-6 w-6 text-emerald-500" />
              </div>
              <h3 className="font-semibold text-foreground mb-2">安全可靠</h3>
              <p className="text-sm text-muted-foreground">
                支付宝官方支付通道，资金安全有保障
              </p>
            </div>

            <div className="bg-card border border-border rounded-xl p-6 text-center">
              <div className="w-12 h-12 bg-blue-500/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <TrendingUp className="h-6 w-6 text-blue-500" />
              </div>
              <h3 className="font-semibold text-foreground mb-2">即时到账</h3>
              <p className="text-sm text-muted-foreground">
                支付成功后积分立即到账，无需等待
              </p>
            </div>

            <div className="bg-card border border-border rounded-xl p-6 text-center">
              <div className="w-12 h-12 bg-purple-500/10 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Gift className="h-6 w-6 text-purple-500" />
              </div>
              <h3 className="font-semibold text-foreground mb-2">限时优惠</h3>
              <p className="text-sm text-muted-foreground">
                充值越多折扣越大，最高可享3折优惠
              </p>
            </div>
          </div>

          {/* 说明 */}
          <div className="mt-12 text-center text-sm text-muted-foreground">
            <p>* 积分不设有效期，可用于生成视频、优化提示词等服务</p>
            <p className="mt-1">* 如有疑问，请联系客服：support@example.com</p>
          </div>
        </div>
      </div>
    </AppLayout>
  )
}

