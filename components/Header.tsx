"use client"

import { useAuth } from "@/contexts/AuthContext"
import { logOut } from "@/lib/firebase"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Navigation } from "@/components/Navigation"
import { Shield, Zap, User, LogOut, Settings, Bell } from "lucide-react"
import Link from "next/link"

export function Header() {
  const { userProfile, user } = useAuth()

  const handleLogout = async () => {
    try {
      await logOut()
    } catch (error) {
      console.error("Logout error:", error)
    }
  }

  const getInitials = (name: string) => {
    return name
      .split(" ")
      .map((word) => word[0])
      .join("")
      .toUpperCase()
      .slice(0, 2)
  }

  return (
    <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-50 animate-fade-in-up lg:pl-64">
      <div className="container mx-auto px-4 py-3">
        <div className="flex items-center justify-between">
          {/* Mobile Navigation + Logo */}
          <div className="flex items-center gap-3">
            <Navigation className="lg:hidden" />
            <Link href="/dashboard" className="flex items-center gap-3 smooth-transition hover:scale-105 lg:hidden">
              <div className="relative">
                <Shield className="h-6 w-6 text-primary smooth-transition" />
                <Zap className="h-3 w-3 text-quantum absolute -top-1 -right-1 quantum-pulse" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-foreground">Q-Secure</h1>
              </div>
            </Link>
          </div>

          {/* Desktop: Page Title Area */}
          <div className="hidden lg:block flex-1">
            <h2 className="text-lg font-semibold text-foreground">Dashboard</h2>
          </div>

          {/* Right side: Balance + Notifications + User menu */}
          <div className="flex items-center gap-4">
            {/* Balance display */}
            <div className="hidden sm:block text-right animate-slide-in-right">
              <p className="text-sm text-muted-foreground">Available Balance</p>
              <p className="text-lg font-semibold text-foreground smooth-transition hover:text-primary">
                ${userProfile?.balance?.toLocaleString() || "0"}
              </p>
            </div>

            {/* Notifications */}
            <Button variant="ghost" size="icon" className="relative">
              <Bell className="h-4 w-4" />
              <span className="absolute -top-1 -right-1 h-3 w-3 bg-destructive rounded-full text-xs flex items-center justify-center text-white">
                2
              </span>
            </Button>

            {/* User dropdown */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  variant="ghost"
                  className="relative h-10 w-10 rounded-full smooth-transition hover:scale-110 focus-ring"
                >
                  <Avatar className="h-10 w-10">
                    <AvatarFallback className="bg-primary text-primary-foreground">
                      {userProfile?.name ? getInitials(userProfile.name) : user?.email ? getInitials(user.email) : "U"}
                    </AvatarFallback>
                  </Avatar>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent className="w-56 animate-scale-in" align="end">
                <DropdownMenuLabel className="font-normal">
                  <div className="flex flex-col space-y-1">
                    <p className="text-sm font-medium leading-none">
                      {userProfile?.name || user?.displayName || "User"}
                    </p>
                    <p className="text-xs leading-none text-muted-foreground">{userProfile?.email || user?.email}</p>
                  </div>
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem asChild className="cursor-pointer smooth-transition-fast hover:bg-primary/5">
                  <Link href="/profile">
                    <User className="mr-2 h-4 w-4" />
                    <span>Profile</span>
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuItem asChild className="cursor-pointer smooth-transition-fast hover:bg-primary/5">
                  <Link href="/settings">
                    <Settings className="mr-2 h-4 w-4" />
                    <span>Settings</span>
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem
                  className="cursor-pointer text-destructive focus:text-destructive smooth-transition-fast hover:bg-destructive/5"
                  onClick={handleLogout}
                >
                  <LogOut className="mr-2 h-4 w-4" />
                  <span>Log out</span>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </div>
    </header>
  )
}
