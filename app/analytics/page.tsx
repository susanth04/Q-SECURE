"use client"

import { Header } from "@/components/Header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ArrowLeft, BarChart3, TrendingUp, TrendingDown, DollarSign, Activity } from "lucide-react"
import Link from "next/link"

export default function AnalyticsPage() {
  return (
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
          <div className="flex items-center gap-3">
            <div className="p-2 bg-primary/10 rounded-lg">
              <BarChart3 className="h-6 w-6 text-primary" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-foreground flex items-center gap-2">
                Financial Analytics
                <Badge variant="secondary">New</Badge>
              </h1>
              <p className="text-muted-foreground">Insights into your spending patterns and financial health</p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card className="card-hover-subtle">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Monthly Spending</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">$2,847</div>
              <p className="text-xs text-muted-foreground flex items-center gap-1">
                <TrendingDown className="h-3 w-3 text-success" />
                12% less than last month
              </p>
            </CardContent>
          </Card>

          <Card className="card-hover-subtle">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Average Transaction</CardTitle>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">$287</div>
              <p className="text-xs text-muted-foreground flex items-center gap-1">
                <TrendingUp className="h-3 w-3 text-warning" />
                5% higher than average
              </p>
            </CardContent>
          </Card>

          <Card className="card-hover-subtle">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Risk Score</CardTitle>
              <BarChart3 className="h-4 w-4 text-success" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-success">Low</div>
              <p className="text-xs text-muted-foreground">Excellent security rating</p>
            </CardContent>
          </Card>

          <Card className="card-hover-subtle">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Savings Rate</CardTitle>
              <TrendingUp className="h-4 w-4 text-success" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-success">23%</div>
              <p className="text-xs text-muted-foreground">Above recommended 20%</p>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <Card className="card-hover-subtle">
            <CardHeader>
              <CardTitle>Spending Categories</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Food & Dining</span>
                  <span className="text-sm font-medium">$847 (30%)</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Transportation</span>
                  <span className="text-sm font-medium">$623 (22%)</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Shopping</span>
                  <span className="text-sm font-medium">$456 (16%)</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Utilities</span>
                  <span className="text-sm font-medium">$321 (11%)</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Other</span>
                  <span className="text-sm font-medium">$600 (21%)</span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="card-hover-subtle">
            <CardHeader>
              <CardTitle>Security Insights</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Quantum Scans Performed</span>
                  <Badge className="bg-quantum text-quantum-foreground">3 this month</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Suspicious Activity</span>
                  <Badge className="bg-success text-success-foreground">None detected</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Risk Level Trend</span>
                  <Badge className="bg-success text-success-foreground">Stable - Low</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Security Score</span>
                  <span className="text-sm font-medium text-success">98/100</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
