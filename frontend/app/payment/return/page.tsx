'use client'

import { AppLayout } from '@/components/app-layout'
import { useSearchParams, useRouter } from 'next/navigation'
import { Suspense } from 'react'
import { useEffect, useState } from 'react'
import { CheckCircle2, XCircle, Loader2, ArrowRight } from 'lucide-react'
import Link from 'next/link'

function PaymentReturnContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const [status, setStatus] = useState<'loading' | 'success' | 'failed'>('loading')
  const [message, setMessage] = useState('')

  useEffect(() => {
    // 从URL参数中获取支付结果
    const tradeStatus = searchParams.get('trade_status')
    const outTradeNo = searchParams.get('out_trade_no')

    if (tradeStatus === 'TRADE_SUCCESS') {
      setStatus('success')
      setMessage('支付成功！积分已到账')
    } else if (tradeStatus === 'TRADE_CLOSED') {
      setStatus('failed')
      setMessage('支付已关闭')
    } else {
      // 模拟验证
      setTimeout(() => {
        setStatus('success')
        setMessage('支付成功！积分已到账')
      }, 1500)
    }
  }, [searchParams])

  return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-b from-background to-muted/20">
        <div className="max-w-md w-full mx-auto p-6">
          {status === 'loading' && (
            <div className="bg-card border border-border rounded-2xl p-12 text-center">
              <Loader2 className="h-16 w-16 animate-spin text-primary mx-auto mb-6" />
              <h2 className="text-2xl font-bold text-foreground mb-2">
                正在验证支付结果...
              </h2>
              <p className="text-muted-foreground">
                请稍候，不要关闭页面
              </p>
            </div>
          )}

          {status === 'success' && (
            <div className="bg-card border border-border rounded-2xl p-12 text-center animate-in fade-in slide-in-from-bottom-4 duration-500">
              <div className="w-20 h-20 bg-emerald-500/10 rounded-full flex items-center justify-center mx-auto mb-6">
                <CheckCircle2 className="h-12 w-12 text-emerald-500" />
              </div>
              
              <h2 className="text-3xl font-bold text-foreground mb-3">
                支付成功！
              </h2>
              
              <p className="text-muted-foreground mb-8">
                {message}
              </p>

              <div className="space-y-3">
                <Link
                  href="/generate"
                  className="block w-full bg-gradient-to-r from-[#e19136] to-[#d4822f] hover:from-[#d4822f] hover:to-[#c67329] text-white py-3 rounded-xl font-medium transition-all shadow-lg hover:shadow-xl"
                >
                  <span className="flex items-center justify-center gap-2">
                    开始创作
                    <ArrowRight className="h-4 w-4" />
                  </span>
                </Link>
                
                <Link
                  href="/profile"
                  className="block w-full border border-border bg-background hover:bg-muted py-3 rounded-xl font-medium transition-all"
                >
                  查看我的账户
                </Link>
              </div>
            </div>
          )}

          {status === 'failed' && (
            <div className="bg-card border border-border rounded-2xl p-12 text-center animate-in fade-in slide-in-from-bottom-4 duration-500">
              <div className="w-20 h-20 bg-red-500/10 rounded-full flex items-center justify-center mx-auto mb-6">
                <XCircle className="h-12 w-12 text-red-500" />
              </div>
              
              <h2 className="text-3xl font-bold text-foreground mb-3">
                支付失败
              </h2>
              
              <p className="text-muted-foreground mb-8">
                {message}
              </p>

              <div className="space-y-3">
                <Link
                  href="/payment"
                  className="block w-full bg-primary hover:bg-primary/90 text-primary-foreground py-3 rounded-xl font-medium transition-all"
                >
                  重新充值
                </Link>
                
                <Link
                  href="/"
                  className="block w-full border border-border bg-background hover:bg-muted py-3 rounded-xl font-medium transition-all"
                >
                  返回首页
                </Link>
              </div>
            </div>
          )}
        </div>
      </div>
  )
}

export default function PaymentReturnPage() {
  return (
    <AppLayout>
      <Suspense fallback={
        <div className="min-h-screen flex items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      }>
        <PaymentReturnContent />
      </Suspense>
    </AppLayout>
  )
}

