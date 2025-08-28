"use client"

import { useAuth } from "@/contexts/AuthContext"
import { RiskDetectionProvider } from "@/contexts/RiskDetectionContext"
import { Header } from "@/components/Header"
import { SendMoneyForm } from "@/components/SendMoneyForm"
import { RiskAnalysisDashboard } from "@/components/RiskAnalysisDashboard"
import { TransactionHistory } from "@/components/TransactionHistory"
import { DashboardStats } from "@/components/DashboardStats"
import { RecentActivity } from "@/components/RecentActivity"
import { EmailVerificationBanner } from "@/components/EmailVerificationBanner"
import { Toaster } from "@/components/ui/toaster"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { ArrowDownLeft, Shield, BarChart3, Settings } from "lucide-react"
import Link from "next/link"

export function Dashboard() {
  const { userProfile, user } = useAuth()

  if (!userProfile) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-muted-foreground">Loading profile...</div>
      </div>
    )
  }

  return (
    <RiskDetectionProvider>
      <div className="min-h-screen bg-background">
        <Header />

        <main className="container mx-auto px-4 py-6 space-y-6">
          <EmailVerificationBanner />

          {/* Welcome section */}
          <div className="space-y-2">
            <h1 className="text-3xl font-bold text-foreground">
              Welcome back, {userProfile.name || user?.displayName || "User"}
            </h1>
            <p className="text-muted-foreground">
              Monitor transactions and manage your secure payments with quantum-enhanced fraud detection.
            </p>
          </div>

          {/* Dashboard Stats */}
          <DashboardStats />

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
              <CardDescription>
                Access key features of your Q-Secure account
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <Link href="/incoming">
                  <Button variant="outline" className="w-full h-auto p-4 flex flex-col gap-2">
                    <ArrowDownLeft className="w-6 h-6 text-green-600" />
                    <span className="font-medium">Incoming</span>
                    <span className="text-xs text-muted-foreground">Analyze incoming payments</span>
                  </Button>
                </Link>
                <Link href="/admin">
                  <Button variant="outline" className="w-full h-auto p-4 flex flex-col gap-2">
                    <Shield className="w-6 h-6 text-blue-600" />
                    <span className="font-medium">Admin</span>
                    <span className="text-xs text-muted-foreground">Anomaly monitoring</span>
                  </Button>
                </Link>
                <Link href="/analytics">
                  <Button variant="outline" className="w-full h-auto p-4 flex flex-col gap-2">
                    <BarChart3 className="w-6 h-6 text-purple-600" />
                    <span className="font-medium">Analytics</span>
                    <span className="text-xs text-muted-foreground">Financial insights</span>
                  </Button>
                </Link>
                <Link href="/settings">
                  <Button variant="outline" className="w-full h-auto p-4 flex flex-col gap-2">
                    <Settings className="w-6 h-6 text-gray-600" />
                    <span className="font-medium">Settings</span>
                    <span className="text-xs text-muted-foreground">Account preferences</span>
                  </Button>
                </Link>
              </div>
            </CardContent>
          </Card>

          {/* Main dashboard grid */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-1 space-y-6">
              <SendMoneyForm />
            </div>
            <div className="xl:col-span-1 space-y-6">
              <RiskAnalysisDashboard />
            </div>
            <div className="xl:col-span-1 space-y-6">
              <RecentActivity />
            </div>
          </div>

          {/* Transaction history */}
          <div className="mt-8">
            <TransactionHistory />
          </div>
        </main>

        <Toaster />
      </div>
    </RiskDetectionProvider>
  )
}
