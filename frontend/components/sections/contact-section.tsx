"use client"

import { User, LogIn, Video as VideoIcon, Heart } from "lucide-react"
import { useReveal } from "@/hooks/use-reveal"
import { useState } from "react"
import { MagneticButton } from "@/components/magnetic-button"
import { useAuth } from "@/store/AuthContext"
import { useRouter } from "next/navigation"
import { authApi } from "@/lib/api/auth"
import { useToast } from "@/hooks/use-toast"

export function ContactSection() {
  const { ref, isVisible } = useReveal(0.3)
  const { user, login, logout } = useAuth()
  const router = useRouter()
  const { toast } = useToast()
  
  const [email, setEmail] = useState('')
  const [code, setCode] = useState('')
  const [countdown, setCountdown] = useState(0)
  const [loading, setLoading] = useState(false)

  const handleSendCode = async () => {
    // 邮箱验证
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
      toast({
        title: '错误',
        description: '请输入正确的邮箱地址',
        variant: 'destructive',
      })
      return
    }

    try {
      setLoading(true)
      const response = await authApi.sendCode(email)
      
      // 显示验证码（测试环境）
      let description = '验证码已发送到您的邮箱'
      if (response.code) {
        console.log('🔐 验证码:', response.code)
        description = `验证码: ${response.code} (已复制到控制台)`
      }
      
      toast({
        title: '成功',
        description,
      })
      
      setCountdown(60)
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer)
            return 0
          }
          return prev - 1
        })
      }, 1000)
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '发送验证码失败',
        variant: 'destructive',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()

    // 邮箱验证
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
      toast({
        title: '错误',
        description: '请输入正确的邮箱地址',
        variant: 'destructive',
      })
      return
    }

    if (!/^\d{6}$/.test(code)) {
      toast({
        title: '错误',
        description: '请输入6位验证码',
        variant: 'destructive',
      })
      return
    }

    try {
      setLoading(true)
      await login(email, code)
      toast({
        title: '成功',
        description: '登录成功',
      })
      setEmail('')
      setCode('')
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || '登录失败',
        variant: 'destructive',
      })
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
    toast({
      title: '成功',
      description: '已退出登录',
    })
  }

  return (
    <section
      ref={ref}
      className="flex h-screen w-screen shrink-0 snap-start items-center px-4 pt-20 md:px-12 md:pt-0 lg:px-16"
    >
      <div className="mx-auto w-full max-w-7xl">
        <div className="grid gap-8 md:grid-cols-[1.2fr_1fr] md:gap-16 lg:gap-24">
          <div className="flex flex-col justify-center">
            <div
              className={`mb-6 transition-all duration-700 md:mb-12 ${
                isVisible ? "translate-x-0 opacity-100" : "-translate-x-12 opacity-0"
              }`}
            >
              <h2 className="mb-2 font-sans text-4xl font-light leading-[1.05] tracking-tight text-foreground md:mb-3 md:text-7xl lg:text-8xl">
                {user ? "个人中心" : "立即开始"}
              </h2>
              <p className="font-mono text-xs text-foreground/60 md:text-base">
                / {user ? "管理您的创作" : "登录开启创作之旅"}
              </p>
            </div>

            {user ? (
              <div className="space-y-4 md:space-y-8">
                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "-translate-x-16 opacity-0"
                  }`}
                  style={{ transitionDelay: "200ms" }}
                >
                  <div className="mb-1 flex items-center gap-2">
                    <User className="h-3 w-3 text-foreground/60" />
                    <span className="font-mono text-xs text-foreground/60">账号</span>
                  </div>
                  <p className="text-base text-foreground md:text-2xl">
                    {user.email}
                  </p>
                </div>

                <div
                  className={`flex gap-4 transition-all duration-700 ${
                    isVisible ? "translate-y-0 opacity-100" : "translate-y-12 opacity-0"
                  }`}
                  style={{ transitionDelay: "350ms" }}
                >
                  <MagneticButton
                    variant="primary"
                    onClick={() => router.push('/generate')}
                    className="flex items-center gap-2"
                  >
                    <VideoIcon className="h-4 w-4" />
                    生成视频
                  </MagneticButton>
                  <MagneticButton
                    variant="secondary"
                    onClick={() => router.push('/profile')}
                    className="flex items-center gap-2"
                  >
                    <Heart className="h-4 w-4" />
                    我的作品
                  </MagneticButton>
                </div>

                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "-translate-x-8 opacity-0"
                  }`}
                  style={{ transitionDelay: "500ms" }}
                >
                  <button
                    onClick={handleLogout}
                    className="font-mono text-xs text-foreground/60 transition-colors hover:text-foreground/90"
                  >
                    退出登录
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4 md:space-y-6">
                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "-translate-x-16 opacity-0"
                  }`}
                  style={{ transitionDelay: "200ms" }}
                >
                  <div className="mb-1 flex items-center gap-2">
                    <LogIn className="h-3 w-3 text-foreground/60" />
                    <span className="font-mono text-xs text-foreground/60">快速开始</span>
                  </div>
                  <p className="text-base text-foreground/90 md:text-xl">
                    使用邮箱登录，即刻开始创作高质量AI视频
                  </p>
                </div>
              </div>
            )}
          </div>

          <div className="flex flex-col justify-center">
            {!user ? (
              <form onSubmit={handleLogin} className="space-y-4 md:space-y-6">
                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "translate-x-16 opacity-0"
                  }`}
                  style={{ transitionDelay: "200ms" }}
                >
                  <label className="mb-1 block font-mono text-xs text-foreground/60 md:mb-2">邮箱地址</label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    maxLength={255}
                    className="w-full border-b border-foreground/30 bg-transparent py-1.5 text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/50 focus:outline-none md:py-2 md:text-base"
                    placeholder="请输入邮箱地址"
                  />
                </div>

                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "translate-x-16 opacity-0"
                  }`}
                  style={{ transitionDelay: "350ms" }}
                >
                  <label className="mb-1 block font-mono text-xs text-foreground/60 md:mb-2">验证码</label>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={code}
                      onChange={(e) => setCode(e.target.value)}
                      required
                      maxLength={6}
                      className="flex-1 border-b border-foreground/30 bg-transparent py-1.5 text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/50 focus:outline-none md:py-2 md:text-base"
                      placeholder="请输入验证码"
                    />
                    <button
                      type="button"
                      onClick={handleSendCode}
                      disabled={countdown > 0 || loading}
                      className="whitespace-nowrap border-b border-foreground/30 py-1.5 font-mono text-xs text-foreground/80 transition-colors hover:border-foreground/50 hover:text-foreground disabled:opacity-50 md:py-2 md:text-sm"
                    >
                      {countdown > 0 ? `${countdown}s` : '发送验证码'}
                    </button>
                  </div>
                </div>

                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-y-0 opacity-100" : "translate-y-12 opacity-0"
                  }`}
                  style={{ transitionDelay: "500ms" }}
                >
                  <MagneticButton
                    variant="primary"
                    size="lg"
                    className="w-full"
                    disabled={loading}
                  >
                    {loading ? "登录中..." : "登录 / 注册"}
                  </MagneticButton>
                </div>
              </form>
            ) : (
              <div className="space-y-6">
                <div
                  className={`transition-all duration-700 ${
                    isVisible ? "translate-x-0 opacity-100" : "translate-x-16 opacity-0"
                  }`}
                  style={{ transitionDelay: "200ms" }}
                >
                  <div className="rounded-lg border border-foreground/10 bg-foreground/5 p-4 backdrop-blur-sm md:p-6">
                    <p className="mb-2 font-mono text-xs text-foreground/60">功能快捷入口</p>
                    <div className="space-y-2 text-sm text-foreground/90">
                      <button
                        onClick={() => router.push('/generate')}
                        className="block w-full text-left transition-colors hover:text-foreground"
                      >
                        → 生成新视频
                      </button>
                      <button
                        onClick={() => router.push('/profile')}
                        className="block w-full text-left transition-colors hover:text-foreground"
                      >
                        → 我的视频
                      </button>
                      <button
                        onClick={() => router.push('/profile')}
                        className="block w-full text-left transition-colors hover:text-foreground"
                      >
                        → 我的收藏
                      </button>
                      <button
                        onClick={() => router.push('/community')}
                        className="block w-full text-left transition-colors hover:text-foreground"
                      >
                        → 浏览社区
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  )
}
