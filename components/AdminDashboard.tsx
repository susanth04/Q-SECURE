"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { useQSecureAPI } from "@/lib/api"
import {
  Shield, AlertTriangle, CheckCircle, Clock, Users, Activity,
  TrendingUp, Zap, Search, Filter, Download, Eye, Lock
} from "lucide-react"

interface AnomalyData {
  transactionId: string
  userId: string
  amount: number
  category: string
  anomalyScore: number
  flags: string[]
  timestamp: string
  status: "flagged" | "reviewing" | "cleared" | "blocked"
  riskFactors: {
    amount: number
    frequency: number
    location: number
    behavioral: number
  }
}

interface AdminStats {
  totalTransactions: number
  flaggedTransactions: number
  falsePositives: number
  accuracy: number
  averageProcessingTime: number
  quantumAnalysisCount: number
}

export function AdminDashboard() {
  const { userProfile } = useAuth()
  const { getSystemStats, getTransactions } = useQSecureAPI()
  
  const [stats, setStats] = useState<AdminStats | null>(null)
  const [anomalies, setAnomalies] = useState<AnomalyData[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedTransaction, setSelectedTransaction] = useState<AnomalyData | null>(null)

  // Check if user has admin access
  const isAdmin = userProfile?.role === 'admin' || userProfile?.email?.includes('admin') || 
                  userProfile?.uid === 'admin' // For demo purposes

  useEffect(() => {
    if (isAdmin) {
      loadAdminData()
    }
  }, [isAdmin])

  const loadAdminData = async () => {
    try {
      const [systemStats, allTransactions] = await Promise.all([
        getSystemStats(),
        getTransactions(100)
      ])

      // Generate admin stats
      const adminStats: AdminStats = {
        totalTransactions: systemStats.total_transactions_processed || 0,
        flaggedTransactions: systemStats.daily_stats?.fraud_detected || 0,
        falsePositives: systemStats.daily_stats?.false_positives || 0,
        accuracy: systemStats.fraud_detection_accuracy || 0,
        averageProcessingTime: systemStats.average_processing_time_ms || 0,
        quantumAnalysisCount: Math.floor((systemStats.total_transactions_processed || 0) * 0.3)
      }

      // Generate mock anomaly data for demo
      const mockAnomalies: AnomalyData[] = allTransactions.transactions
        .filter((tx: any) => tx.status === 'FLAGGED' || Math.random() > 0.8)
        .slice(0, 20)
        .map((tx: any, index: number) => ({
          transactionId: tx.id,
          userId: `user_${tx.id.slice(-3)}`,
          amount: tx.amount,
          category: tx.category,
          anomalyScore: tx.risk_score || Math.random() * 100,
          flags: generateFlags(tx),
          timestamp: tx.date,
          status: tx.status === 'FLAGGED' ? 'flagged' : ['reviewing', 'cleared', 'blocked'][index % 3] as any,
          riskFactors: {
            amount: Math.floor(Math.random() * 100),
            frequency: Math.floor(Math.random() * 100),
            location: Math.floor(Math.random() * 100),
            behavioral: Math.floor(Math.random() * 100)
          }
        }))

      setStats(adminStats)
      setAnomalies(mockAnomalies)
    } catch (error) {
      console.error('Failed to load admin data:', error)
    } finally {
      setLoading(false)
    }
  }

  const generateFlags = (tx: any): string[] => {
    const possibleFlags = [
      'High amount deviation',
      'Unusual time pattern',
      'New recipient',
      'Velocity threshold exceeded',
      'Geographic anomaly',
      'Behavioral change detected',
      'Quantum circuit instability'
    ]
    
    const numFlags = Math.floor(Math.random() * 3) + 1
    return possibleFlags.slice(0, numFlags)
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'flagged': return 'bg-destructive text-destructive-foreground'
      case 'reviewing': return 'bg-warning text-warning-foreground'
      case 'cleared': return 'bg-success text-success-foreground'
      case 'blocked': return 'bg-gray-800 text-gray-100'
      default: return 'bg-secondary text-secondary-foreground'
    }
  }

  const getRiskColor = (score: number) => {
    if (score >= 80) return 'text-red-600'
    if (score >= 60) return 'text-orange-600'
    if (score >= 40) return 'text-yellow-600'
    return 'text-green-600'
  }

  if (!isAdmin) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="mx-auto w-12 h-12 bg-destructive/10 rounded-full flex items-center justify-center mb-4">
              <Lock className="w-6 h-6 text-destructive" />
            </div>
            <CardTitle>Access Restricted</CardTitle>
            <CardDescription>
              Admin privileges required to access this dashboard
            </CardDescription>
          </CardHeader>
          <CardContent className="text-center">
            <p className="text-sm text-muted-foreground mb-4">
              Contact your system administrator for access
            </p>
            <Button variant="outline" onClick={() => window.history.back()}>
              Go Back
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading admin dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-6">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-10 h-10 bg-primary/10 rounded-lg flex items-center justify-center">
              <Shield className="w-5 h-5 text-primary" />
            </div>
            <div>
              <h1 className="text-3xl font-bold">Admin Dashboard</h1>
              <p className="text-muted-foreground">Q-Secure Fraud Detection System</p>
            </div>
          </div>
          
          <Alert>
            <Lock className="h-4 w-4" />
            <AlertDescription>
              <strong>Confidential:</strong> This dashboard contains sensitive fraud detection data. 
              Access is logged and monitored.
            </AlertDescription>
          </Alert>
        </div>

        {/* Stats Overview */}
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Total Transactions</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.totalTransactions.toLocaleString()}</div>
                <p className="text-xs text-muted-foreground">+12% from last month</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Flagged Transactions</CardTitle>
                <AlertTriangle className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-orange-600">{stats.flaggedTransactions}</div>
                <p className="text-xs text-muted-foreground">
                  {((stats.flaggedTransactions / stats.totalTransactions) * 100).toFixed(2)}% flag rate
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Detection Accuracy</CardTitle>
                <TrendingUp className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-green-600">
                  {(stats.accuracy * 100).toFixed(1)}%
                </div>
                <p className="text-xs text-muted-foreground">
                  {stats.falsePositives} false positives
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Quantum Analysis</CardTitle>
                <Zap className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-purple-600">{stats.quantumAnalysisCount}</div>
                <p className="text-xs text-muted-foreground">Advanced scans performed</p>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <Tabs defaultValue="anomalies" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="anomalies">Anomaly Detection</TabsTrigger>
            <TabsTrigger value="patterns">Pattern Analysis</TabsTrigger>
            <TabsTrigger value="reports">Reports & Export</TabsTrigger>
          </TabsList>

          <TabsContent value="anomalies" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5" />
                  Flagged Transactions
                </CardTitle>
                <CardDescription>
                  Transactions requiring manual review or investigation
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {anomalies.map((anomaly) => (
                    <div
                      key={anomaly.transactionId}
                      className="border rounded-lg p-4 hover:bg-muted/50 cursor-pointer transition-colors"
                      onClick={() => setSelectedTransaction(anomaly)}
                    >
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-3">
                          <Badge className={getStatusColor(anomaly.status)}>
                            {anomaly.status.toUpperCase()}
                          </Badge>
                          <span className="font-mono text-sm">{anomaly.transactionId}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className={`font-bold ${getRiskColor(anomaly.anomalyScore)}`}>
                            {anomaly.anomalyScore.toFixed(1)}%
                          </span>
                          <Button variant="ghost" size="sm">
                            <Eye className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                        <div>
                          <span className="text-muted-foreground">Amount:</span>
                          <span className="ml-2 font-medium">${anomaly.amount.toLocaleString()}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Category:</span>
                          <span className="ml-2">{anomaly.category}</span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">User:</span>
                          <span className="ml-2">{anomaly.userId}</span>
                        </div>
                      </div>
                      
                      <div className="mt-3 flex flex-wrap gap-1">
                        {anomaly.flags.map((flag, index) => (
                          <Badge key={index} variant="outline" className="text-xs">
                            {flag}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="patterns" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Pattern Analysis Dashboard</CardTitle>
                <CardDescription>
                  Advanced fraud pattern detection and trend analysis
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-center py-12">
                  <TrendingUp className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                  <p className="text-muted-foreground">
                    Pattern analysis dashboard coming soon...
                  </p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="reports" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Download className="w-5 h-5" />
                  Reports & Data Export
                </CardTitle>
                <CardDescription>
                  Generate and export fraud detection reports
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <Button variant="outline" className="w-full justify-start">
                    <Download className="w-4 h-4 mr-2" />
                    Export Anomaly Report (CSV)
                  </Button>
                  <Button variant="outline" className="w-full justify-start">
                    <Download className="w-4 h-4 mr-2" />
                    Export Transaction Data (JSON)
                  </Button>
                  <Button variant="outline" className="w-full justify-start">
                    <Download className="w-4 h-4 mr-2" />
                    Generate Compliance Report (PDF)
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Transaction Detail Modal */}
        {selectedTransaction && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <Card className="w-full max-w-2xl max-h-[90vh] overflow-y-auto">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  Transaction Details
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onClick={() => setSelectedTransaction(null)}
                  >
                    ✕
                  </Button>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-medium text-muted-foreground">Transaction ID</label>
                    <p className="font-mono">{selectedTransaction.transactionId}</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-muted-foreground">Anomaly Score</label>
                    <p className={`text-2xl font-bold ${getRiskColor(selectedTransaction.anomalyScore)}`}>
                      {selectedTransaction.anomalyScore.toFixed(1)}%
                    </p>
                  </div>
                </div>

                <div>
                  <label className="text-sm font-medium text-muted-foreground mb-2 block">Risk Factors</label>
                  <div className="grid grid-cols-2 gap-4">
                    {Object.entries(selectedTransaction.riskFactors).map(([factor, score]) => (
                      <div key={factor} className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="capitalize">{factor}</span>
                          <span>{score}%</span>
                        </div>
                        <div className="w-full bg-muted rounded-full h-2">
                          <div 
                            className={`h-2 rounded-full ${
                              score >= 80 ? 'bg-red-500' : 
                              score >= 60 ? 'bg-orange-500' : 
                              score >= 40 ? 'bg-yellow-500' : 'bg-green-500'
                            }`}
                            style={{ width: `${score}%` }}
                          ></div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="text-sm font-medium text-muted-foreground mb-2 block">Detection Flags</label>
                  <div className="flex flex-wrap gap-2">
                    {selectedTransaction.flags.map((flag, index) => (
                      <Badge key={index} variant="destructive">
                        {flag}
                      </Badge>
                    ))}
                  </div>
                </div>

                <div className="flex gap-2">
                  <Button variant="outline" className="flex-1">
                    Mark as False Positive
                  </Button>
                  <Button variant="destructive" className="flex-1">
                    Block Transaction
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}
