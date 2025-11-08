'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { cn } from '@/lib/utils'
import { 
  Home, 
  Sparkles, 
  Layers, 
  Image, 
  Lightbulb, 
  Users,
  User,
  Coins
} from 'lucide-react'

const routes = [
  {
    label: '首页',
    href: '/',
    icon: Home
  },
  {
    label: '智能创作',
    href: '/smart-create',
    icon: Sparkles
  },
  {
    label: '批量生产',
    href: '/batch',
    icon: Layers
  },
  {
    label: '模板市场',
    href: '/templates',
    icon: Image
  },
  {
    label: '灵感广场',
    href: '/inspiration',
    icon: Lightbulb
  },
  {
    label: '社区',
    href: '/community',
    icon: Users
  },
  {
    label: '充值中心',
    href: '/payment',
    icon: Coins
  },
  {
    label: '个人中心',
    href: '/profile',
    icon: User
  }
]

export function MainNav() {
  const pathname = usePathname()

  return (
    <nav className="flex items-center space-x-6 border-b px-6 py-4">
      <Link href="/" className="flex items-center space-x-2">
        <Sparkles className="h-6 w-6 text-purple-600" />
        <span className="font-bold text-xl">流光艺境</span>
      </Link>

      <div className="flex items-center space-x-4 ml-auto">
        {routes.map((route) => (
          <Link
            key={route.href}
            href={route.href}
            className={cn(
              'flex items-center space-x-2 text-sm font-medium transition-colors hover:text-primary',
              pathname === route.href
                ? 'text-black dark:text-white'
                : 'text-muted-foreground'
            )}
          >
            <route.icon className="h-4 w-4" />
            <span>{route.label}</span>
          </Link>
        ))}
      </div>
    </nav>
  )
}

