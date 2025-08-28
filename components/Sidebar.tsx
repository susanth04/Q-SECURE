"use client"

import { Navigation } from "@/components/Navigation"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Shield, Zap, TrendingUp } from "lucide-react"

export function Sidebar() {
  return (
    <div className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 lg:z-50 lg:bg-background lg:border-r">
      <div className="flex flex-col flex-1 min-h-0 pt-5 pb-4 overflow-y-auto">
        {/* Logo */}
        <div className="flex items-center gap-2 px-4 mb-8">
          <div className="relative">
            <Shield className="h-8 w-8 text-primary" />
            <Zap className="h-4 w-4 text-quantum absolute -top-1 -right-1" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-foreground">Q-Secure</h1>
            <p className="text-xs text-muted-foreground">Quantum Fraud Detection</p>
          </div>
        </div>

        {/* Navigation */}
        <div className="px-4 mb-6">
          <Navigation />
        </div>

        {/* Security Status Card */}
        <div className="px-4 mt-auto">
          <Card className="bg-gradient-to-br from-primary/5 to-quantum/5 border-primary/20">
            <CardHeader className="pb-3">
              <CardTitle className="text-sm flex items-center gap-2">
                <Shield className="h-4 w-4 text-primary" />
                Security Status
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-muted-foreground">Protection Level</span>
                  <Badge className="bg-success text-success-foreground text-xs">High</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-muted-foreground">Quantum Scans</span>
                  <span className="text-xs font-medium">Active</span>
                </div>
                <div className="flex items-center gap-1 text-xs text-quantum">
                  <TrendingUp className="h-3 w-3" />
                  <span>All systems operational</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
