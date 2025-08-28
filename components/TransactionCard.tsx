"use client"

import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { cn } from "@/lib/utils"
import type { Transaction } from "@/lib/transactionData"
import { ArrowUpRight, Shield, Zap, Clock, CheckCircle, XCircle, AlertTriangle } from "lucide-react"

interface TransactionCardProps {
  transaction: Transaction
}

export function TransactionCard({ transaction }: TransactionCardProps) {
  const getRiskColor = (level: string) => {
    switch (level) {
      case "high":
        return "text-destructive"
      case "medium":
        return "text-warning"
      default:
        return "text-success"
    }
  }

  const getRiskBadgeVariant = (level: string) => {
    switch (level) {
      case "high":
        return "destructive"
      case "medium":
        return "secondary"
      default:
        return "outline"
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="h-4 w-4 text-success" />
      case "flagged":
        return <XCircle className="h-4 w-4 text-destructive" />
      case "pending":
        return <Clock className="h-4 w-4 text-warning animate-pulse" />
      case "cancelled":
        return <XCircle className="h-4 w-4 text-muted-foreground" />
      default:
        return <AlertTriangle className="h-4 w-4 text-muted-foreground" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "text-success"
      case "flagged":
        return "text-destructive"
      case "pending":
        return "text-warning"
      default:
        return "text-muted-foreground"
    }
  }

  const formatDate = (date: Date) => {
    const now = new Date()
    const diffInHours = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60))

    if (diffInHours < 1) return "Just now"
    if (diffInHours < 24) return `${diffInHours}h ago`
    if (diffInHours < 48) return "Yesterday"

    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: date.getFullYear() !== now.getFullYear() ? "numeric" : undefined,
    })
  }

  return (
    <Card className="border-border/50 card-hover-subtle animate-fade-in-up">
      <CardContent className="p-4">
        <div className="flex items-start justify-between">
          {/* Transaction details */}
          <div className="flex-1 space-y-2">
            <div className="flex items-center gap-2">
              <ArrowUpRight className="h-4 w-4 text-muted-foreground smooth-transition" />
              <span className="font-medium text-foreground">{transaction.recipientName}</span>
              <div className="smooth-transition hover:scale-110">{getStatusIcon(transaction.status)}</div>
            </div>

            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <span>{transaction.category}</span>
              <span>•</span>
              <span>{formatDate(transaction.timestamp)}</span>
            </div>

            {/* Risk analysis */}
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1 data-point">
                <Shield className="h-3 w-3 text-muted-foreground" />
                <span className={cn("text-xs font-medium", getRiskColor(transaction.riskLevel))}>
                  {transaction.riskScore}/100
                </span>
              </div>

              <Badge
                variant={getRiskBadgeVariant(transaction.riskLevel)}
                className="text-xs smooth-transition hover:scale-105"
              >
                {transaction.riskLevel.toUpperCase()}
              </Badge>

              {transaction.quantumAnalyzed && (
                <div className="flex items-center gap-1 smooth-transition hover:scale-110">
                  <Zap className="h-3 w-3 text-quantum quantum-pulse" />
                  <span className="text-xs text-quantum">Quantum</span>
                </div>
              )}
            </div>
          </div>

          {/* Amount and status */}
          <div className="text-right space-y-1">
            <div className="text-lg font-semibold text-foreground smooth-transition hover:text-primary">
              ${transaction.amount.toLocaleString()}
            </div>
            <div className={cn("text-xs font-medium capitalize smooth-transition", getStatusColor(transaction.status))}>
              {transaction.status}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
