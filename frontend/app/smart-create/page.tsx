'use client'

import { AppLayout } from '@/components/app-layout'
import { SmartCreateForm } from '@/components/smart-create-form'

export default function SmartCreatePage() {
  return (
    <AppLayout>
      <div className="container mx-auto max-w-7xl px-6 py-12">
        {/* 标题 */}
        <div className="mb-12 space-y-4">
          <div className="inline-block rounded-full border border-foreground/20 bg-foreground/15 px-4 py-1.5 backdrop-blur-md">
            <p className="font-mono text-xs text-foreground/90">智能创作</p>
          </div>
          <h1 className="font-sans text-6xl font-light tracking-tight text-foreground">
            AI驱动的视频创作
          </h1>
          <p className="max-w-2xl text-lg text-foreground/80">
            所想即所得，让AI帮您创作专业视频内容
          </p>
        </div>

        {/* 创作表单 */}
        <SmartCreateForm />
      </div>
    </AppLayout>
  )
}
