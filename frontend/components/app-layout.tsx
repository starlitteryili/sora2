"use client"

import { Shader, ChromaFlow, Swirl } from "shaders/react"
import { CustomCursor } from "@/components/custom-cursor"
import { GrainOverlay } from "@/components/grain-overlay"
import { MagneticButton } from "@/components/magnetic-button"
import { useRef, useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { useAuth } from "@/store/AuthContext"
import { Coins } from "lucide-react"
import { creditsApi } from "@/lib/api/credits"

interface AppLayoutProps {
  children: React.ReactNode
  showNav?: boolean
}

export function AppLayout({ children, showNav = true }: AppLayoutProps) {
  const router = useRouter()
  const { user } = useAuth()
  const [isLoaded, setIsLoaded] = useState(false)
  const [balance, setBalance] = useState<number>(0)
  const shaderContainerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (user) {
      // 初始加载积分
      const loadBalance = () => {
        creditsApi.getBalance()
          .then(({ balance }) => setBalance(balance))
          .catch(console.error)
      }
      
      loadBalance()
      
      // 每30秒自动刷新一次积分
      const interval = setInterval(loadBalance, 30000)
      
      return () => clearInterval(interval)
    }
  }, [user])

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

  return (
    <main className="relative min-h-screen w-full overflow-x-hidden bg-background">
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
      {showNav && (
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

          <div className="hidden items-center gap-6 md:flex">
            <button
              onClick={() => router.push('/generate')}
              className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
            >
              生成视频
              <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
            </button>
            <button
              onClick={() => router.push('/batch')}
              className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
            >
              批量生产
              <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
            </button>
            <button
              onClick={() => router.push('/templates')}
              className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
            >
              模板库
              <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
            </button>
            <button
              onClick={() => router.push('/inspiration')}
              className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
            >
              灵感广场
              <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
            </button>
            <button
              onClick={() => router.push('/community')}
              className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
            >
              社区
              <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
            </button>
            {user && (
              <button
                onClick={() => router.push('/profile')}
                className="group relative font-sans text-sm font-medium text-foreground/80 transition-colors hover:text-foreground"
              >
                个人中心
                <span className="absolute -bottom-1 left-0 h-px w-0 bg-foreground transition-all duration-300 group-hover:w-full" />
              </button>
            )}
          </div>

          <div className="flex items-center gap-4">
            {user && (
              <div className="flex items-center gap-2 rounded-full border border-foreground/20 bg-foreground/15 px-4 py-2 backdrop-blur-md">
                <Coins className="h-4 w-4 text-[#e19136]" />
                <span className="font-mono text-sm text-foreground">{balance.toLocaleString()}</span>
              </div>
            )}
            {user ? (
              <MagneticButton variant="secondary" onClick={() => router.push('/recharge')}>
                充值
              </MagneticButton>
            ) : (
              <MagneticButton variant="secondary" onClick={() => router.push('/login')}>
                登录
              </MagneticButton>
            )}
          </div>
        </nav>
      )}

      {/* 主内容区域 */}
      <div
        className={`relative z-10 transition-opacity duration-700 ${
          isLoaded ? "opacity-100" : "opacity-0"
        } ${showNav ? "pt-24" : ""}`}
      >
        {children}
      </div>
      
      {/* 备案信息 */}
      <footer className="relative z-10 border-t border-foreground/10 bg-background/50 backdrop-blur-md py-4 text-center">
        <div className="container mx-auto px-6">
          <p className="text-xs text-foreground/60">
            <a 
              href="https://beian.miit.gov.cn" 
              target="_blank" 
              rel="noopener noreferrer"
              className="hover:text-foreground transition-colors"
            >
              辽ICP备2025067625号
            </a>
          </p>
        </div>
      </footer>
    </main>
  )
}

