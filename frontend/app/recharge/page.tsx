"use client"

import { Shader, Swirl } from "shaders/react"
import { CustomCursor } from "@/components/custom-cursor"
import { GrainOverlay } from "@/components/grain-overlay"
import { MagneticButton } from "@/components/magnetic-button"
import { useRef, useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { useAuth } from "@/store/AuthContext"
import { useToast } from "@/hooks/use-toast"
import { creditsApi } from "@/lib/api/credits"
import { Coins, CreditCard, QrCode, ArrowLeft } from "lucide-react"

const RECHARGE_OPTIONS = [
  { amount: 2.4, credits: 240, popular: false },
  { amount: 10, credits: 1000, popular: false },
  { amount: 50, credits: 5000, popular: true },
  { amount: 100, credits: 10000, popular: false },
  { amount: 200, credits: 20000, popular: false },
]

export default function RechargePage() {
  const router = useRouter()
  const { user } = useAuth()
  const { toast } = useToast()

  const [isLoaded, setIsLoaded] = useState(false)
  const shaderContainerRef = useRef<HTMLDivElement>(null)
  const [balance, setBalance] = useState<number>(0)
  const [selectedAmount, setSelectedAmount] = useState<number | null>(null)
  const [loading, setLoading] = useState(false)
  const [qrCodeUrl, setQrCodeUrl] = useState<string | null>(null)

  useEffect(() => {
    if (!user) {
      router.push('/')
      return
    }

    const checkShaderReady = () => {
      if (shaderContainerRef.current) {
        const canvas = shaderContainerRef.current.querySelector("canvas")
        if (canvas && canvas.width > 0 && canvas.height > 0) {
          setIsLoaded(true)
          return true
        }
      }
      return false
    }

    if (checkShaderReady()) return

    const intervalId = setInterval(() => {
      if (checkShaderReady()) {
        clearInterval(intervalId)
      }
    }, 100)

    const fallbackTimer = setTimeout(() => {
      setIsLoaded(true)
    }, 1500)

    return () => {
      clearInterval(intervalId)
      clearTimeout(fallbackTimer)
    }
  }, [user, router])

  useEffect(() => {
    if (user) {
      loadBalance()
    }
  }, [user])

  const loadBalance = async () => {
    try {
      const { balance: currentBalance } = await creditsApi.getBalance()
      setBalance(currentBalance)
    } catch (error: any) {
      console.error('Failed to load balance:', error)
    }
  }

  const handleRecharge = async () => {
    if (!selectedAmount) {
      toast({
        title: '请选择充值金额',
        variant: 'destructive',
      })
      return
    }

    try {
      setLoading(true)
      const order = await creditsApi.createRechargeOrder(selectedAmount, 'wechat')
      setQrCodeUrl(order.qrCode)
      
      toast({
        title: '充值订单已创建',
        description: '请使用微信扫码支付',
      })
    } catch (error: any) {
      toast({
        title: '创建订单失败',
        description: error.message,
        variant: 'destructive',
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-black text-white">
      <CustomCursor />
      <GrainOverlay />

      <div
        ref={shaderContainerRef}
        className="fixed inset-0 z-0"
        style={{ contain: "strict" }}
      >
        <Shader className="h-full w-full">
          <Swirl
            colorA="#1275d8"
            colorB="#e19136"
            speed={0.8}
            scale={1.2}
          />
        </Shader>
      </div>

      <div
        className={`relative z-10 transition-opacity duration-1000 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        {/* 顶部导航 */}
        <nav className="fixed top-0 left-0 right-0 z-20 border-b border-foreground/10 bg-background/30 backdrop-blur-md">
          <div className="container mx-auto flex items-center justify-between px-6 py-4">
            <button
              onClick={() => router.back()}
              className="flex items-center gap-2 transition-transform hover:scale-105"
            >
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-foreground/15 backdrop-blur-md transition-all duration-300 hover:scale-110 hover:bg-foreground/25">
                <ArrowLeft className="h-5 w-5" />
              </div>
              <span className="font-sans text-lg font-medium">充值中心</span>
            </button>

            <div className="flex items-center gap-3">
              <button
                className="flex items-center gap-2 rounded-lg bg-foreground/10 px-4 py-2 backdrop-blur-sm transition-all hover:bg-foreground/20"
              >
                <Coins className="h-5 w-5 text-yellow-500" />
                <span className="font-mono text-sm font-medium">{balance}</span>
              </button>
            </div>
          </div>
        </nav>

        {/* 主内容 */}
        <div className="container mx-auto px-6 pt-32 pb-16">
          <div className="mx-auto max-w-5xl">
            <div className="mb-12 text-center">
              <h1 className="mb-4 animate-in fade-in slide-in-from-bottom-4 font-sans text-6xl font-light text-foreground duration-1000">
                充值积分
              </h1>
              <p className="animate-in fade-in slide-in-from-bottom-4 font-mono text-sm text-foreground/60 duration-1000 delay-100">
                / 1元 = 100积分 | 生成一次视频消耗240积分
              </p>
            </div>

            {!qrCodeUrl ? (
              <div className="grid gap-6 animate-in fade-in slide-in-from-bottom-4 duration-1000 delay-200 sm:grid-cols-2 lg:grid-cols-3">
                {RECHARGE_OPTIONS.map((option, index) => (
                  <div
                    key={option.amount}
                    onClick={() => setSelectedAmount(option.amount)}
                    style={{ animationDelay: `${200 + index * 100}ms` }}
                    className={`group relative cursor-pointer overflow-hidden rounded-lg border transition-all animate-in fade-in slide-in-from-bottom-4 duration-1000 hover:scale-105 hover:shadow-2xl ${
                      selectedAmount === option.amount
                        ? 'border-blue-500 bg-blue-500/10 shadow-lg shadow-blue-500/20'
                        : 'border-foreground/10 bg-background/30 backdrop-blur-md hover:border-foreground/30'
                    }`}
                  >
                    {option.popular && (
                      <div className="absolute right-4 top-4">
                        <span className="rounded-full bg-gradient-to-r from-pink-500 to-purple-500 px-3 py-1 text-xs font-medium">
                          推荐
                        </span>
                      </div>
                    )}
                    <div className="p-8">
                      <div className="mb-4 flex items-baseline gap-2">
                        <span className="font-sans text-4xl font-light text-foreground">
                          ¥{option.amount}
                        </span>
                      </div>
                      <div className="flex items-center gap-2 text-foreground/60">
                        <Coins className="h-4 w-4 text-yellow-500" />
                        <span className="font-mono text-sm">{option.credits} 积分</span>
                      </div>
                      <p className="mt-4 font-mono text-xs text-foreground/40">
                        可生成 {Math.floor(option.credits / 240)} 次视频
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="animate-in fade-in zoom-in-95 rounded-lg border border-foreground/10 bg-background/30 p-12 text-center backdrop-blur-md duration-500">
                <QrCode className="mx-auto mb-6 h-16 w-16 animate-pulse text-foreground/60" />
                <h2 className="mb-4 font-sans text-2xl font-light text-foreground">
                  请使用微信扫码支付
                </h2>
                <div className="mx-auto mb-6 h-64 w-64 rounded-lg bg-white p-4">
                  <img 
                    src={qrCodeUrl} 
                    alt="微信支付二维码" 
                    className="h-full w-full object-contain"
                    onError={(e) => {
                      (e.target as HTMLImageElement).style.display = 'none';
                      (e.target as HTMLImageElement).parentElement!.innerHTML = '<div class="flex h-full items-center justify-center text-black"><p class="text-sm">二维码加载失败</p></div>';
                    }}
                  />
                </div>
                <p className="mb-2 font-mono text-sm text-foreground/60">
                  订单金额: ¥{selectedAmount}
                </p>
                <p className="mb-6 font-mono text-xs text-foreground/40">
                  订单将在15分钟后过期
                </p>
                <MagneticButton
                  variant="secondary"
                  onClick={() => {
                    setQrCodeUrl(null)
                    setSelectedAmount(null)
                  }}
                >
                  返回选择
                </MagneticButton>
              </div>
            )}

            {!qrCodeUrl && (
              <div className="mt-8 flex justify-center">
                <MagneticButton
                  variant="primary"
                  onClick={handleRecharge}
                  disabled={!selectedAmount || loading}
                >
                  {loading ? '创建订单中...' : '立即充值'}
                </MagneticButton>
              </div>
            )}

            <div className="mt-12 animate-in fade-in slide-in-from-bottom-4 rounded-lg border border-foreground/10 bg-background/20 p-6 backdrop-blur-sm duration-1000 delay-500">
              <h3 className="mb-4 flex items-center gap-2 font-sans text-lg font-light text-foreground">
                <CreditCard className="h-5 w-5" />
                支付说明
              </h3>
              <ul className="space-y-2 font-mono text-sm text-foreground/60">
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  目前仅支持微信支付
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  充值成功后积分立即到账
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  1元 = 100积分
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  生成一次视频消耗240积分
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  单次最高充值200元（20000积分）
                </li>
                <li className="flex items-center gap-2">
                  <span className="h-1 w-1 rounded-full bg-foreground/60"></span>
                  如有问题请联系客服
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

