"use client"

import { useState } from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet"
import { Badge } from "@/components/ui/badge"
import { Home, Send, History, User, Settings, Menu, Shield, BarChart3, ArrowDownLeft } from "lucide-react"
import { cn } from "@/lib/utils"

const navigationItems = [
  {
    title: "Dashboard",
    href: "/dashboard",
    icon: Home,
    description: "Overview and quick actions",
  },
  {
    title: "Send Money",
    href: "/send",
    icon: Send,
    description: "Transfer funds securely",
  },
  {
    title: "Incoming",
    href: "/incoming",
    icon: ArrowDownLeft,
    description: "Analyze incoming payments",
    badge: "Security",
  },
  {
    title: "Transactions",
    href: "/transactions",
    icon: History,
    description: "View transaction history",
  },
  {
    title: "Analytics",
    href: "/analytics",
    icon: BarChart3,
    description: "Financial insights",
    badge: "New",
  },
  {
    title: "Profile",
    href: "/profile",
    icon: User,
    description: "Manage your account",
  },
  {
    title: "Settings",
    href: "/settings",
    icon: Settings,
    description: "App preferences",
  },
]

interface NavigationProps {
  className?: string
}

export function Navigation({ className }: NavigationProps) {
  const pathname = usePathname()
  const [open, setOpen] = useState(false)

  const NavigationContent = () => (
    <div className="space-y-2">
      {navigationItems.map((item) => {
        const isActive = pathname === item.href
        return (
          <Link key={item.href} href={item.href} onClick={() => setOpen(false)}>
            <div
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-all hover:bg-accent hover:text-accent-foreground",
                isActive ? "bg-accent text-accent-foreground" : "text-muted-foreground",
              )}
            >
              <item.icon className="h-4 w-4" />
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <span className="font-medium">{item.title}</span>
                  {item.badge && (
                    <Badge variant="secondary" className="text-xs">
                      {item.badge}
                    </Badge>
                  )}
                </div>
                <p className="text-xs text-muted-foreground hidden sm:block">{item.description}</p>
              </div>
            </div>
          </Link>
        )
      })}
    </div>
  )

  return (
    <>
      {/* Desktop Navigation */}
      <nav className={cn("hidden lg:block", className)}>
        <NavigationContent />
      </nav>

      {/* Mobile Navigation */}
      <Sheet open={open} onOpenChange={setOpen}>
        <SheetTrigger asChild className="lg:hidden">
          <Button variant="ghost" size="icon" className="h-9 w-9">
            <Menu className="h-4 w-4" />
            <span className="sr-only">Toggle navigation menu</span>
          </Button>
        </SheetTrigger>
        <SheetContent side="left" className="w-64">
          <div className="flex items-center gap-2 mb-6">
            <Shield className="h-6 w-6 text-primary" />
            <span className="font-bold">Q-Secure</span>
          </div>
          <NavigationContent />
        </SheetContent>
      </Sheet>
    </>
  )
}
