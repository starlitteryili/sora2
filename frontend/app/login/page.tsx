"use client"

import { Shader, ChromaFlow, Swirl } from "shaders/react"
import { CustomCursor } from "@/components/custom-cursor"
import { GrainOverlay } from "@/components/grain-overlay"
import { MagneticButton } from "@/components/magnetic-button"
import { useRef, useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { useAuth } from "@/store/AuthContext"
import { authApi } from "@/lib/api/auth"
import { useToast } from "@/hooks/use-toast"

type LoginMode = 'code' | 'password'
type AuthMode = 'login' | 'register'

export default function LoginPage() {
  const router = useRouter()
  const { login } = useAuth()
  const { toast } = useToast()

  const [isLoaded, setIsLoaded] = useState(false)
  const shaderContainerRef = useRef<HTMLDivElement>(null)
  
  const [loginMode, setLoginMode] = useState<LoginMode>('code')
  const [authMode, setAuthMode] = useState<AuthMode>('login')
  
  // 验证码登录
  const [email, setEmail] = useState('')
  const [code, setCode] = useState('')
  const [countdown, setCountdown] = useState(0)
  
  // 密码登录/注册
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [username, setUsername] = useState('')
  
  const [loading, setLoading] = useState(false)

  useEffect(() => {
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
  }, [])

  const handleSendCode = async () => {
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
      await authApi.sendCode(email)
      toast({
        title: '成功',
        description: '验证码已发送到您的邮箱，请查收',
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

  const handleCodeLogin = async (e: React.FormEvent) => {
    e.preventDefault()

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
      router.push('/')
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

  const handlePasswordAuth = async (e: React.FormEvent) => {
    e.preventDefault()

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
      toast({
        title: '错误',
        description: '请输入正确的邮箱地址',
        variant: 'destructive',
      })
      return
    }

    if (password.length < 6) {
      toast({
        title: '错误',
        description: '密码至少6个字符',
        variant: 'destructive',
      })
      return
    }

    if (authMode === 'register') {
      if (password !== confirmPassword) {
        toast({
          title: '错误',
          description: '两次密码输入不一致',
          variant: 'destructive',
        })
        return
      }

      if (!username.trim()) {
        toast({
          title: '错误',
          description: '请输入用户名',
          variant: 'destructive',
        })
        return
      }
    }

    try {
      setLoading(true)
      
      if (authMode === 'register') {
        // 注册
        await authApi.register({ email, password, username })
        toast({
          title: '成功',
          description: '注册成功，请登录',
        })
        setAuthMode('login')
        setPassword('')
        setConfirmPassword('')
      } else {
        // 登录（passwordLogin已经设置了token）
        await authApi.passwordLogin({ email, password })
        // 重新加载用户信息
        window.location.href = '/'
      }
    } catch (error: any) {
      toast({
        title: '错误',
        description: error.message || (authMode === 'register' ? '注册失败' : '登录失败'),
        variant: 'destructive',
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="relative h-screen w-full overflow-hidden bg-background">
      <CustomCursor />
      <GrainOverlay />

      {/* Shader背景 */}
      <div
        ref={shaderContainerRef}
        className={`fixed inset-0 z-0 transition-opacity duration-700 ${isLoaded ? "opacity-100" : "opacity-0"}`}
        style={{ contain: "strict" }}
      >
        <Shader className="h-full w-full">
          <Swirl
            colorA="#1275d8"
            colorB="#e19136"
            speed={0.8}
            detail={0.8}
            blend={50}
            coarseX={40}
            coarseY={40}
            mediumX={40}
            mediumY={40}
            fineX={40}
            fineY={40}
          />
          <ChromaFlow
            baseColor="#0066ff"
            upColor="#0066ff"
            downColor="#d1d1d1"
            leftColor="#e19136"
            rightColor="#e19136"
            intensity={0.9}
            radius={1.8}
            momentum={25}
            maskType="alpha"
            opacity={0.97}
          />
        </Shader>
        <div className="absolute inset-0 bg-black/20" />
      </div>

      {/* 导航栏 */}
      <nav
        className={`fixed left-0 right-0 top-0 z-50 flex items-center justify-between px-6 py-6 transition-opacity duration-700 md:px-12 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        <button
          onClick={() => router.push('/')}
          className="flex items-center gap-2 transition-transform hover:scale-105"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-foreground/15 backdrop-blur-md transition-all duration-300 hover:scale-110 hover:bg-foreground/25">
            <span className="font-sans text-xl font-bold text-foreground">L</span>
          </div>
          <span className="font-sans text-xl font-semibold tracking-tight text-foreground">流光艺境</span>
        </button>

        <MagneticButton variant="secondary" onClick={() => router.push('/community')}>
          浏览社区
        </MagneticButton>
      </nav>

      {/* 主内容 */}
      <div
        className={`relative z-10 flex h-screen items-center justify-center px-6 transition-opacity duration-700 md:px-12 ${
          isLoaded ? "opacity-100" : "opacity-0"
        }`}
      >
        <div className="w-full max-w-md">
          <div className="rounded-2xl border border-foreground/10 bg-background/30 p-8 backdrop-blur-md md:p-12">
            <div className="mb-8">
              <h1 className="mb-2 font-sans text-4xl font-light text-foreground md:text-5xl">
                {loginMode === 'password' && authMode === 'register' ? '注册账号' : '登录'}
              </h1>
              <p className="font-mono text-sm text-foreground/60">
                / {loginMode === 'code' ? '使用邮箱验证码登录' : authMode === 'register' ? '创建新账号' : '使用密码登录'}
              </p>
            </div>

            {/* 登录方式切换 */}
            <div className="mb-6 flex gap-2 rounded-lg border border-foreground/10 bg-background/20 p-1">
              <button
                onClick={() => {
                  setLoginMode('code')
                  setAuthMode('login')
                }}
                className={`flex-1 rounded-md px-4 py-2 font-mono text-xs transition-all ${
                  loginMode === 'code'
                    ? 'bg-[#e19136] text-white shadow-md'
                    : 'text-foreground/60 hover:text-foreground'
                }`}
              >
                验证码登录
              </button>
              <button
                onClick={() => {
                  setLoginMode('password')
                  setAuthMode('login')
                }}
                className={`flex-1 rounded-md px-4 py-2 font-mono text-xs transition-all ${
                  loginMode === 'password' && authMode === 'login'
                    ? 'bg-[#e19136] text-white shadow-md'
                    : 'text-foreground/60 hover:text-foreground'
                }`}
              >
                密码登录
              </button>
              <button
                onClick={() => {
                  setLoginMode('password')
                  setAuthMode('register')
                }}
                className={`flex-1 rounded-md px-4 py-2 font-mono text-xs transition-all ${
                  loginMode === 'password' && authMode === 'register'
                    ? 'bg-[#e19136] text-white shadow-md'
                    : 'text-foreground/60 hover:text-foreground'
                }`}
              >
                注册账号
              </button>
            </div>

            {/* 验证码登录表单 */}
            {loginMode === 'code' && (
              <form onSubmit={handleCodeLogin} className="space-y-6">
                <div>
                  <label className="mb-2 block font-mono text-xs text-foreground/80">
                    邮箱地址
                  </label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="请输入邮箱地址"
                    maxLength={255}
                    required
                    className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="mb-2 block font-mono text-xs text-foreground/80">
                    验证码
                  </label>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={code}
                      onChange={(e) => setCode(e.target.value)}
                      placeholder="请输入验证码"
                      maxLength={6}
                      required
                      className="flex-1 rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={handleSendCode}
                      disabled={countdown > 0 || loading}
                      className="whitespace-nowrap rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-mono text-xs text-foreground transition-colors hover:bg-background/80 disabled:opacity-50"
                    >
                      {countdown > 0 ? `${countdown}s` : '发送验证码'}
                    </button>
                  </div>
                </div>

                {loading ? (
                  <div className="w-full rounded-lg border border-foreground/20 bg-background/50 px-6 py-4 text-center font-sans text-sm text-foreground/60">
                    登录中...
                  </div>
                ) : (
                  <button type="submit" className="w-full">
                    <MagneticButton
                      size="lg"
                      variant="primary"
                      className="w-full"
                    >
                      登录 / 注册
                    </MagneticButton>
                  </button>
                )}
              </form>
            )}

            {/* 密码登录/注册表单 */}
            {loginMode === 'password' && (
              <form onSubmit={handlePasswordAuth} className="space-y-6">
                <div>
                  <label className="mb-2 block font-mono text-xs text-foreground/80">
                    邮箱地址
                  </label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="请输入邮箱地址"
                    maxLength={255}
                    required
                    className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                  />
                </div>

                {authMode === 'register' && (
                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      用户名
                    </label>
                    <input
                      type="text"
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      placeholder="请输入用户名"
                      maxLength={50}
                      required
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                    />
                  </div>
                )}

                <div>
                  <label className="mb-2 block font-mono text-xs text-foreground/80">
                    密码
                  </label>
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={authMode === 'register' ? '至少6个字符' : '请输入密码'}
                    minLength={6}
                    required
                    className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                  />
                </div>

                {authMode === 'register' && (
                  <div>
                    <label className="mb-2 block font-mono text-xs text-foreground/80">
                      确认密码
                    </label>
                    <input
                      type="password"
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      placeholder="请再次输入密码"
                      minLength={6}
                      required
                      className="w-full rounded-lg border border-foreground/20 bg-background/50 px-4 py-3 font-sans text-sm text-foreground placeholder:text-foreground/40 focus:border-foreground/40 focus:outline-none"
                    />
                  </div>
                )}

                {loading ? (
                  <div className="w-full rounded-lg border border-foreground/20 bg-background/50 px-6 py-4 text-center font-sans text-sm text-foreground/60">
                    {authMode === 'register' ? '注册中...' : '登录中...'}
                  </div>
                ) : (
                  <button type="submit" className="w-full">
                    <MagneticButton
                      size="lg"
                      variant="primary"
                      className="w-full"
                    >
                      {authMode === 'register' ? '注册账号' : '登录'}
                    </MagneticButton>
                  </button>
                )}
              </form>
            )}

            {/* 提示信息 */}
            <div className="mt-6 rounded-lg border border-foreground/10 bg-foreground/5 p-4">
              <p className="mb-2 font-mono text-xs font-medium text-foreground/80">提示：</p>
              <ul className="space-y-1 font-mono text-xs text-foreground/60">
                {loginMode === 'code' ? (
                  <>
                    <li>• 验证码将发送到您的邮箱，有效期5分钟</li>
                    <li>• 首次登录将自动注册账号</li>
                    <li>• 请检查垃圾邮件文件夹</li>
                  </>
                ) : authMode === 'register' ? (
                  <>
                    <li>• 密码至少6个字符</li>
                    <li>• 注册成功后请使用密码登录</li>
                    <li>• 新用户将获得初始积分</li>
                  </>
                ) : (
                  <>
                    <li>• 使用邮箱和密码登录</li>
                    <li>• 如果忘记密码，请使用验证码登录</li>
                    <li>• 登录后即可使用视频生成功能</li>
                  </>
                )}
              </ul>
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}
