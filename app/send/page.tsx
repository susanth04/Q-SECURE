"use client"

import { useState } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Header } from "@/components/Header"
import { SendMoneyForm } from "@/components/SendMoneyForm"
import { RiskAnalysisDashboard } from "@/components/RiskAnalysisDashboard"
import { RecentRecipients } from "@/components/RecentRecipients"
import { TransactionSummary } from "@/components/TransactionSummary"
import { RiskDetectionProvider } from "@/contexts/RiskDetectionContext"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { ArrowLeft, Send, TrendingUp, Clock, Shield } from "lucide-react"
import { Button } from "@/components/ui/button"
import Link from "next/link"

export default function SendMoneyPage() {
  const { user, userProfile } = useAuth()
  const [selectedRecipient, setSelectedRecipient] = useState<any>(null)
  const [transactionData, setTransactionData] = useState({
    amount: 0,
    recipient: "",
    category: "",
    riskLevel: "low" as "low" | "medium" | "high",
  })

  const handleRecipientSelect = (recipient: any) => {
    setSelectedRecipient(recipient)
    setTransactionData((prev) => ({
      ...prev,
      recipient: recipient.name,
    }))
  }

  const stats = [
    {
      title: "Available Balance",
      value: `$${userProfile?.balance?.toLocaleString() || "10,000"}`,
      icon: TrendingUp,
      color: "text-success",
    },
    {
      title: "Pending Transactions",
      value: "2",
      icon: Clock,
      color: "text-warning",
    },
    {
      title: "Security Level",
      value: "High",
      icon: Shield,
      color: "text-quantum",
    },
  ]

  return (
    <RiskDetectionProvider>
      <div className="min-h-screen bg-background">
        <Header />

        <main className="container mx-auto px-4 py-8">
          <div className="mb-6">
            <Link href="/dashboard">
              <Button variant="ghost" className="mb-4">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Dashboard
              </Button>
            </Link>
            <div className="flex items-center gap-3 mb-4">
              <div className="p-2 bg-primary/10 rounded-lg">
                <Send className="h-6 w-6 text-primary" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-foreground">Send Money</h1>
                <p className="text-muted-foreground">Send secure payments with quantum-enhanced fraud detection</p>
              </div>
            </div>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
            {stats.map((stat, index) => (
              <Card key={index} className="card-hover-subtle">
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
                  <stat.icon className={`h-4 w-4 ${stat.color}`} />
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${stat.color}`}>{stat.value}</div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Main Content Grid */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
            {/* Left Column - Send Money Form */}
            <div className="xl:col-span-1 space-y-6">
              <SendMoneyForm selectedRecipient={selectedRecipient} onTransactionDataChange={setTransactionData} />
              <RecentRecipients onSelectRecipient={handleRecipientSelect} />
            </div>

            {/* Middle Column - Risk Analysis */}
            <div className="xl:col-span-1 space-y-6">
              <RiskAnalysisDashboard />
            </div>

            {/* Right Column - Transaction Summary */}
            <div className="xl:col-span-1 space-y-6">
              <TransactionSummary
                amount={transactionData.amount}
                recipient={transactionData.recipient}
                category={transactionData.category}
                riskLevel={transactionData.riskLevel}
                estimatedFee={transactionData.amount * 0.01} // 1% fee
                processingTime="Instant"
              />

              {/* Quick Actions */}
              <Card className="card-hover-subtle">
                <CardHeader>
                  <CardTitle>Quick Actions</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <Button variant="outline" className="w-full justify-start bg-transparent">
                    <Clock className="h-4 w-4 mr-2" />
                    Schedule Payment
                  </Button>
                  <Button variant="outline" className="w-full justify-start bg-transparent">
                    <TrendingUp className="h-4 w-4 mr-2" />
                    Set up Recurring
                  </Button>
                  <Button variant="outline" className="w-full justify-start bg-transparent">
                    <Shield className="h-4 w-4 mr-2" />
                    Request Payment
                  </Button>
                </CardContent>
              </Card>
            </div>
          </div>
        </main>
      </div>
    </RiskDetectionProvider>
  )
}
