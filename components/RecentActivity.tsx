"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { ArrowUpRight, ArrowDownLeft, Clock, CheckCircle, AlertTriangle } from "lucide-react"
import { getUserTransactions } from "@/lib/firebase"

interface Transaction {
  id: string
  type: "sent" | "received"
  amount: number
  recipientName?: string
  senderName?: string
  status: "completed" | "pending" | "failed"
  timestamp: any
  riskLevel?: "low" | "medium" | "high"
  category?: string
}

export function RecentActivity() {
  const { user } = useAuth()
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (user?.uid) {
      loadRecentTransactions()
    }
  }, [user])

  const loadRecentTransactions = async () => {
    if (!user?.uid) return

    try {
      const userTransactions = await getUserTransactions(user.uid)
      const recentTxns = userTransactions.slice(0, 5).map((tx: any) => ({
        id: tx.id,
        type: tx.type || "sent",
        amount: tx.amount || 0,
        recipientName: tx.recipientName || "Unknown",
        senderName: tx.senderName || "Unknown",
        status: tx.status || "completed",
        timestamp: tx.timestamp,
        riskLevel: tx.riskLevel || "low",
        category: tx.category || "Transfer",
      }))
      setTransactions(recentTxns)
    } catch (error) {
      console.error("Failed to load recent transactions:", error)
      // Use mock data as fallback
      const mockTransactions: Transaction[] = [
        {
          id: "1",
          type: "sent",
          amount: 250,
          recipientName: "Alice Johnson",
          status: "completed",
          timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000),
          riskLevel: "low",
          category: "Food & Dining",
        },
        {
          id: "2",
          type: "received",
          amount: 500,
          senderName: "Bob Smith",
          status: "completed",
          timestamp: new Date(Date.now() - 5 * 60 * 60 * 1000),
          riskLevel: "low",
          category: "Business",
        },
        {
          id: "3",
          type: "sent",
          amount: 75,
          recipientName: "Carol Davis",
          status: "pending",
          timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000),
          riskLevel: "medium",
          category: "Utilities",
        },
      ]
      setTransactions(mockTransactions)
    } finally {
      setLoading(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="h-4 w-4 text-success" />
      case "pending":
        return <Clock className="h-4 w-4 text-warning" />
      case "failed":
        return <AlertTriangle className="h-4 w-4 text-destructive" />
      default:
        return <Clock className="h-4 w-4 text-muted-foreground" />
    }
  }

  const getRiskBadgeColor = (riskLevel: string) => {
    switch (riskLevel) {
      case "high":
        return "bg-destructive text-destructive-foreground"
      case "medium":
        return "bg-warning text-warning-foreground"
      default:
        return "bg-success text-success-foreground"
    }
  }

  const formatTime = (timestamp: any) => {
    const date = timestamp?.toDate ? timestamp.toDate() : new Date(timestamp)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60))
    const diffDays = Math.floor(diffHours / 24)

    if (diffHours < 1) return "Just now"
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`
    return date.toLocaleDateString()
  }

  const getInitials = (name: string) => {
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
  }

  if (loading) {
    return (
      <Card className="card-hover-subtle">
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {Array.from({ length: 3 }).map((_, i) => (
              <div key={i} className="flex items-center space-x-4 animate-pulse">
                <div className="w-10 h-10 bg-muted rounded-full" />
                <div className="flex-1 space-y-2">
                  <div className="h-4 bg-muted rounded w-3/4" />
                  <div className="h-3 bg-muted rounded w-1/2" />
                </div>
                <div className="h-6 bg-muted rounded w-16" />
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="card-hover-subtle">
      <CardHeader>
        <CardTitle>Recent Activity</CardTitle>
      </CardHeader>
      <CardContent>
        {transactions.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            <p>No recent transactions</p>
            <p className="text-sm">Your transaction history will appear here</p>
          </div>
        ) : (
          <div className="space-y-4">
            {transactions.map((transaction) => (
              <div key={transaction.id} className="flex items-center space-x-4">
                <div className="relative">
                  <Avatar className="h-10 w-10">
                    <AvatarImage src="/placeholder.svg" />
                    <AvatarFallback className="text-sm">
                      {getInitials(
                        transaction.type === "sent" ? transaction.recipientName || "U" : transaction.senderName || "U",
                      )}
                    </AvatarFallback>
                  </Avatar>
                  <div className="absolute -bottom-1 -right-1 bg-background rounded-full p-0.5">
                    {transaction.type === "sent" ? (
                      <ArrowUpRight className="h-3 w-3 text-destructive" />
                    ) : (
                      <ArrowDownLeft className="h-3 w-3 text-success" />
                    )}
                  </div>
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <p className="text-sm font-medium truncate">
                      {transaction.type === "sent"
                        ? `To ${transaction.recipientName}`
                        : `From ${transaction.senderName}`}
                    </p>
                    {getStatusIcon(transaction.status)}
                  </div>
                  <div className="flex items-center gap-2">
                    <p className="text-xs text-muted-foreground">{transaction.category}</p>
                    <Badge className={`text-xs ${getRiskBadgeColor(transaction.riskLevel || "low")}`}>
                      {transaction.riskLevel?.toUpperCase()}
                    </Badge>
                  </div>
                </div>
                <div className="text-right">
                  <p
                    className={`text-sm font-medium ${
                      transaction.type === "sent" ? "text-destructive" : "text-success"
                    }`}
                  >
                    {transaction.type === "sent" ? "-" : "+"}${transaction.amount.toFixed(2)}
                  </p>
                  <p className="text-xs text-muted-foreground">{formatTime(transaction.timestamp)}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
