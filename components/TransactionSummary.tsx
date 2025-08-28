"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { DollarSign, User, Tag, Calendar, Shield } from "lucide-react"

interface TransactionSummaryProps {
  amount: number
  recipient: string
  category: string
  riskLevel: "low" | "medium" | "high"
  estimatedFee: number
  processingTime: string
}

export function TransactionSummary({
  amount,
  recipient,
  category,
  riskLevel,
  estimatedFee,
  processingTime,
}: TransactionSummaryProps) {
  const getRiskBadgeColor = (level: string) => {
    switch (level) {
      case "low":
        return "bg-success text-success-foreground"
      case "medium":
        return "bg-warning text-warning-foreground"
      case "high":
        return "bg-destructive text-destructive-foreground"
      default:
        return "bg-secondary text-secondary-foreground"
    }
  }

  const total = amount + estimatedFee

  return (
    <Card className="card-hover-subtle">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <DollarSign className="h-5 w-5" />
          Transaction Summary
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <DollarSign className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm">Amount</span>
            </div>
            <span className="font-medium">${amount.toFixed(2)}</span>
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <User className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm">Recipient</span>
            </div>
            <span className="font-medium text-sm">{recipient || "Not selected"}</span>
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Tag className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm">Category</span>
            </div>
            <span className="font-medium text-sm">{category || "Not selected"}</span>
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Shield className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm">Risk Level</span>
            </div>
            <Badge className={getRiskBadgeColor(riskLevel)}>{riskLevel}</Badge>
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Calendar className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm">Processing Time</span>
            </div>
            <span className="font-medium text-sm">{processingTime}</span>
          </div>
        </div>

        <Separator />

        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span>Transaction Amount</span>
            <span>${amount.toFixed(2)}</span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span>Processing Fee</span>
            <span>${estimatedFee.toFixed(2)}</span>
          </div>
          <Separator />
          <div className="flex items-center justify-between font-medium">
            <span>Total</span>
            <span>${total.toFixed(2)}</span>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
