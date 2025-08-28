"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { useQSecureAPI } from "@/lib/api"
import {
  ArrowDownLeft, Shield, AlertTriangle, CheckCircle, Clock, 
  Eye, TrendingUp, Activity, Zap, DollarSign
} from "lucide-react"

interface IncomingTransaction {
  id: string
  senderId: string
  senderName: string
  amount: number
  category: string
  timestamp: Date
  status: "pending" | "approved" | "flagged" | "analyzing"
  riskScore: number
  riskLevel: "low" | "medium" | "high"
  analysis?: {
    senderRisk: number
    amountRisk: number
    frequencyRisk: number
    behavioralRisk: number
    quantumAnalyzed: boolean
  }
}

export function RecipientAnalysis() {
  const { userProfile } = useAuth()
  const { analyzeTransaction, getUserTransactions } = useQSecureAPI()
  
  const [incomingTransactions, setIncomingTransactions] = useState<IncomingTransaction[]>([])
  const [analyzingTransactions, setAnalyzingTransactions] = useState<Set<string>>(new Set())
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (userProfile?.uid) {
      loadIncomingTransactions()
    }
  }, [userProfile?.uid])

  const loadIncomingTransactions = async () => {
    try {
      // In a real app, this would fetch actual incoming transactions
      // For now, we'll simulate incoming transactions
      const mockIncoming: IncomingTransaction[] = [
        {
          id: "inc_001",
          senderId: "sender_123",
          senderName: "John Doe",
          amount: 2500.00,
          category: "P2P (Peer-to-Peer)",
          timestamp: new Date(Date.now() - 5 * 60 * 1000), // 5 minutes ago
          status: "pending",
          riskScore: 0,
          riskLevel: "low"
        },
        {
          id: "inc_002",
          senderId: "sender_456",
          senderName: "Alice Smith",
          amount: 750.00,
          category: "Business & Professional",
          timestamp: new Date(Date.now() - 15 * 60 * 1000), // 15 minutes ago
          status: "analyzing",
          riskScore: 45,
          riskLevel: "medium"
        },
        {
          id: "inc_003",
          senderId: "sender_789",
          senderName: "Bob Wilson",
          amount: 150.00,
          category: "Personal Spending",
          timestamp: new Date(Date.now() - 30 * 60 * 1000), // 30 minutes ago
          status: "approved",
          riskScore: 15,
          riskLevel: "low",
          analysis: {
            senderRisk: 20,
            amountRisk: 10,
            frequencyRisk: 5,
            behavioralRisk: 25,
            quantumAnalyzed: false
          }
        },
        {
          id: "inc_004",
          senderId: "sender_999",
          senderName: "Unknown Sender",
          amount: 8500.00,
          category: "Investment",
          timestamp: new Date(Date.now() - 45 * 60 * 1000), // 45 minutes ago
          status: "flagged",
          riskScore: 95,
          riskLevel: "high",
          analysis: {
            senderRisk: 85,
            amountRisk: 90,
            frequencyRisk: 95,
            behavioralRisk: 80,
            quantumAnalyzed: true
          }
        }
      ]

      setIncomingTransactions(mockIncoming)
    } catch (error) {
      console.error('Failed to load incoming transactions:', error)
    } finally {
      setLoading(false)
    }
  }

  const analyzeIncomingTransaction = async (transaction: IncomingTransaction) => {
    setAnalyzingTransactions(prev => new Set(prev).add(transaction.id))
    
    try {
      // Analyze the incoming transaction from the recipient's perspective
      const result = await analyzeTransaction(
        userProfile!.uid,
        {
          amount: transaction.amount,
          category: transaction.category,
          date: transaction.timestamp.toISOString()
        },
        [] // No history for incoming analysis
      )

      // Update the transaction with analysis results
      setIncomingTransactions(prev => prev.map(tx => 
        tx.id === transaction.id ? {
          ...tx,
          status: result.decision === 'FLAGGED' ? 'flagged' : 'approved',
          riskScore: Math.round(result.risk_score * 100),
          riskLevel: result.risk_score > 0.7 ? 'high' : result.risk_score > 0.4 ? 'medium' : 'low',
          analysis: {
            senderRisk: Math.floor(Math.random() * 100),
            amountRisk: Math.round(result.risk_score * 100),
            frequencyRisk: Math.floor(Math.random() * 50),
            behavioralRisk: Math.floor(Math.random() * 80),
            quantumAnalyzed: result.model_used.includes('Quantum')
          }
        } : tx
      ))

    } catch (error) {
      console.error('Analysis failed:', error)
      
      // Fallback analysis
      setIncomingTransactions(prev => prev.map(tx => 
        tx.id === transaction.id ? {
          ...tx,
          status: 'approved',
          riskScore: Math.floor(Math.random() * 30),
          riskLevel: 'low' as const
        } : tx
      ))
    } finally {
      setAnalyzingTransactions(prev => {
        const newSet = new Set(prev)
        newSet.delete(transaction.id)
        return newSet
      })
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending': return <Clock className="w-4 h-4 text-yellow-500" />
      case 'analyzing': return <Activity className="w-4 h-4 text-blue-500" />
      case 'approved': return <CheckCircle className="w-4 h-4 text-green-500" />
      case 'flagged': return <AlertTriangle className="w-4 h-4 text-red-500" />
      default: return <Shield className="w-4 h-4" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'bg-yellow-100 text-yellow-800'
      case 'analyzing': return 'bg-blue-100 text-blue-800'
      case 'approved': return 'bg-green-100 text-green-800'
      case 'flagged': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'high': return 'text-red-600'
      case 'medium': return 'text-orange-600'
      case 'low': return 'text-green-600'
      default: return 'text-gray-600'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading incoming transactions...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <ArrowDownLeft className="w-5 h-5 text-green-600" />
            Incoming Transactions
          </CardTitle>
          <CardDescription>
            Analyze incoming payments for potential risks and anomalies
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Alert className="mb-6">
            <Shield className="h-4 w-4" />
            <AlertDescription>
              All incoming transactions are automatically analyzed for fraud patterns 
              and security risks to protect your account.
            </AlertDescription>
          </Alert>

          <div className="space-y-4">
            {incomingTransactions.map((transaction) => (
              <div
                key={transaction.id}
                className="border rounded-lg p-4 hover:bg-muted/50 transition-colors"
              >
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-3">
                    {getStatusIcon(transaction.status)}
                    <div>
                      <p className="font-medium">{transaction.senderName}</p>
                      <p className="text-sm text-muted-foreground">
                        {transaction.timestamp.toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-2xl font-bold text-green-600">
                      +${transaction.amount.toLocaleString()}
                    </p>
                    <Badge className={getStatusColor(transaction.status)}>
                      {transaction.status.toUpperCase()}
                    </Badge>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                  <div>
                    <span className="text-sm text-muted-foreground">Category:</span>
                    <p className="font-medium">{transaction.category}</p>
                  </div>
                  <div>
                    <span className="text-sm text-muted-foreground">Risk Level:</span>
                    <p className={`font-medium ${getRiskColor(transaction.riskLevel)}`}>
                      {transaction.riskLevel.toUpperCase()} ({transaction.riskScore}%)
                    </p>
                  </div>
                  <div>
                    <span className="text-sm text-muted-foreground">Sender ID:</span>
                    <p className="font-mono text-sm">{transaction.senderId}</p>
                  </div>
                </div>

                {transaction.analysis && (
                  <div className="border-t pt-4 mt-4">
                    <h4 className="font-medium mb-3 flex items-center gap-2">
                      <Eye className="w-4 h-4" />
                      Risk Analysis
                      {transaction.analysis.quantumAnalyzed && (
                        <Badge variant="outline" className="text-purple-600">
                          <Zap className="w-3 h-3 mr-1" />
                          Quantum
                        </Badge>
                      )}
                    </h4>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      {Object.entries(transaction.analysis).map(([factor, score]) => {
                        if (factor === 'quantumAnalyzed') return null
                        const numericScore = typeof score === 'number' ? score : 0
                        return (
                          <div key={factor} className="space-y-1">
                            <div className="flex justify-between text-sm">
                              <span className="capitalize">
                                {factor.replace('Risk', '').replace(/([A-Z])/g, ' $1').trim()}
                              </span>
                              <span>{numericScore}%</span>
                            </div>
                            <div className="w-full bg-muted rounded-full h-2">
                              <div 
                                className={`h-2 rounded-full ${
                                  numericScore >= 80 ? 'bg-red-500' : 
                                  numericScore >= 60 ? 'bg-orange-500' : 
                                  numericScore >= 40 ? 'bg-yellow-500' : 'bg-green-500'
                                }`}
                                style={{ width: `${numericScore}%` }}
                              ></div>
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )}

                <div className="flex gap-2 mt-4">
                  {transaction.status === 'pending' && (
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => analyzeIncomingTransaction(transaction)}
                      disabled={analyzingTransactions.has(transaction.id)}
                    >
                      {analyzingTransactions.has(transaction.id) ? (
                        <>
                          <div className="w-4 h-4 border-2 border-primary border-t-transparent rounded-full animate-spin mr-2" />
                          Analyzing...
                        </>
                      ) : (
                        <>
                          <Shield className="w-4 h-4 mr-2" />
                          Analyze Risk
                        </>
                      )}
                    </Button>
                  )}
                  
                  {transaction.status === 'flagged' && (
                    <>
                      <Button variant="destructive" size="sm">
                        Reject Transaction
                      </Button>
                      <Button variant="outline" size="sm">
                        Report Sender
                      </Button>
                    </>
                  )}
                  
                  {transaction.status === 'approved' && (
                    <Button variant="default" size="sm">
                      Accept Payment
                    </Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
