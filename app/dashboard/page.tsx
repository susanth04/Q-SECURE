"use client"

import { useAuth } from "@/contexts/AuthContext"
import { Header } from "@/components/Header"
import { SendMoneyForm } from "@/components/SendMoneyForm"
import { RiskAnalysisDashboard } from "@/components/RiskAnalysisDashboard"
import { TransactionHistory } from "@/components/TransactionHistory"
import { DashboardStats } from "@/components/DashboardStats"
import { RecentActivity } from "@/components/RecentActivity"
import { EmailVerificationBanner } from "@/components/EmailVerificationBanner"
import { RiskDetectionProvider } from "@/contexts/RiskDetectionContext"

export default function DashboardPage() {
  const { user, userProfile } = useAuth()

  if (!userProfile) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-muted-foreground">Loading dashboard...</div>
      </div>
    )
  }

  return (
    <RiskDetectionProvider>
      <div className="min-h-screen bg-background">
        <Header />

        <main className="container mx-auto px-4 py-8">
          <EmailVerificationBanner />

          {/* Welcome section */}
          <div className="space-y-2 mb-8">
            <h1 className="text-3xl font-bold text-foreground">
              Welcome back, {userProfile.name || user?.displayName || "User"}
            </h1>
            <p className="text-muted-foreground">
              Monitor transactions and manage your secure payments with quantum-enhanced fraud detection.
            </p>
          </div>

          {/* Dashboard Stats */}
          <DashboardStats className="mb-8" />

          {/* Main dashboard grid */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-8 mb-8">
            {/* Left Column - Send Money Form */}
            <div className="xl:col-span-1">
              <SendMoneyForm />
            </div>

            {/* Middle Column - Risk Analysis */}
            <div className="xl:col-span-1">
              <RiskAnalysisDashboard />
            </div>

            {/* Right Column - Recent Activity */}
            <div className="xl:col-span-1">
              <RecentActivity />
            </div>
          </div>

          {/* Transaction History */}
          <TransactionHistory />
        </main>
      </div>
    </RiskDetectionProvider>
  )
}
