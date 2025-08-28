"use client"

import { useAuth } from "@/contexts/AuthContext"
import { RiskAnalysisDashboard } from "@/components/RiskAnalysisDashboard"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Shield, TrendingUp, AlertTriangle, CheckCircle } from "lucide-react"

export default function RiskAnalysisPage() {
  const { userProfile, loading } = useAuth()

  if (loading) {
    return (
      <div className="container mx-auto p-6">
        <div className="animate-pulse space-y-6">
          <div className="h-8 bg-muted rounded w-1/3" />
          <div className="h-64 bg-muted rounded" />
        </div>
      </div>
    )
  }

  if (!userProfile) {
    return (
      <div className="container mx-auto p-6">
        <Card>
          <CardContent className="flex items-center justify-center py-12">
            <p className="text-muted-foreground">Please sign in to access risk analysis</p>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Risk Analysis Center</h1>
          <p className="text-muted-foreground">Advanced fraud detection and quantum security analysis</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-2">
          <Shield className="h-4 w-4" />
          Quantum Enhanced
        </Badge>
      </div>

      {/* User Risk Profile */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5" />
            Your Risk Profile
          </CardTitle>
          <CardDescription>Current security assessment and account status</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center gap-3 p-4 bg-muted/30 rounded-lg">
              <CheckCircle className="h-8 w-8 text-success" />
              <div>
                <p className="font-medium">Account Status</p>
                <p className="text-sm text-muted-foreground">Verified & Active</p>
              </div>
            </div>

            <div className="flex items-center gap-3 p-4 bg-muted/30 rounded-lg">
              <Shield className="h-8 w-8 text-primary" />
              <div>
                <p className="font-medium">Risk Level</p>
                <Badge
                  variant={
                    userProfile.riskProfile === "high"
                      ? "destructive"
                      : userProfile.riskProfile === "medium"
                        ? "secondary"
                        : "default"
                  }
                >
                  {userProfile.riskProfile?.toUpperCase() || "LOW"}
                </Badge>
              </div>
            </div>

            <div className="flex items-center gap-3 p-4 bg-muted/30 rounded-lg">
              <AlertTriangle className="h-8 w-8 text-warning" />
              <div>
                <p className="font-medium">Security Score</p>
                <p className="text-sm text-muted-foreground">85/100</p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Main Risk Analysis Dashboard */}
      <RiskAnalysisDashboard />
    </div>
  )
}
