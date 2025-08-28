"use client"

import { useState, useEffect, useMemo } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { useQSecureAPI, qsecureAPI, type FraudCheckRequest, type FraudCheckResponse } from "@/lib/api"
import {
  generateMockTransactions,
  type Transaction,
} from "@/lib/transactionData"
import { getUserTransactions } from "@/lib/firebase"
import { 
  History, Search, Shield, Zap, AlertTriangle, CheckCircle, Clock, Loader2, 
  Activity, RefreshCw
} from "lucide-react"

const ITEMS_PER_PAGE = 8

interface AnalysisResult {
  classical: FraudCheckResponse
  quantum?: FraudCheckResponse
  insights?: any
}

interface EnhancedTransaction extends Transaction {
  analysis?: AnalysisResult
  analyzing?: boolean
}

export function TransactionHistory() {
  const { userProfile } = useAuth()
  const { analyzeTransaction } = useQSecureAPI()
  
  const [transactions, setTransactions] = useState<EnhancedTransaction[]>([])
  const [filteredTransactions, setFilteredTransactions] = useState<EnhancedTransaction[]>([])
  const [currentPage, setCurrentPage] = useState(1)
  const [searchTerm, setSearchTerm] = useState("")
  const [statusFilter, setStatusFilter] = useState("all")
  const [riskFilter, setRiskFilter] = useState("all")
  const [isLoading, setIsLoading] = useState(true)
  const [quantumInsights, setQuantumInsights] = useState<any>(null)
  const [apiHealth, setApiHealth] = useState<any>(null)
  const [riskThresholds, setRiskThresholds] = useState<any>(null)

  // Load data on component mount
  useEffect(() => {
    if (userProfile?.uid) {
      loadAllData()
    }
  }, [userProfile?.uid])

  const loadAllData = async () => {
    setIsLoading(true)
    await Promise.all([
      loadTransactions(),
      loadQuantumInsights(),
      loadApiHealth(),
      loadRiskThresholds()
    ])
    setIsLoading(false)
  }

  const loadTransactions = async () => {
    if (!userProfile?.uid) return
    
    try {
      // First try to get real transactions from Firebase
      console.log("Loading transactions from Firebase...")
      const firebaseTransactions = await getUserTransactions(userProfile.uid)
      console.log("Firebase transactions loaded:", firebaseTransactions.length)
      
      if (firebaseTransactions.length > 0) {
        // Convert Firebase transactions to our enhanced format
        const enhancedTransactions: EnhancedTransaction[] = firebaseTransactions.map((tx: any) => ({
          id: tx.id,
          userId: tx.userId || userProfile.uid,
          recipientId: tx.recipientId || 'unknown',
          recipientName: tx.recipientName || 'Unknown',
          amount: tx.amount || 0,
          category: tx.category || 'Unknown',
          timestamp: tx.timestamp?.toDate ? tx.timestamp.toDate() : new Date(tx.timestamp),
          status: tx.status || "completed",
          riskScore: tx.riskScore || 0,
          riskLevel: tx.riskLevel || "low",
          description: tx.description || `${tx.category} transaction`,
          quantumAnalyzed: tx.quantumAnalyzed || false
        }))

        setTransactions(enhancedTransactions)
        console.log('Using Firebase transactions:', enhancedTransactions.length)
        return
      }
    } catch (error) {
      console.warn("Firebase transactions failed, trying Q-Secure API:", error)
    }

    try {
      // Fallback to Q-Secure API transactions
      const apiTransactions = await qsecureAPI.getUserTransactions(userProfile.uid, 25)
      
      // Convert API transactions to our enhanced format
      const enhancedTransactions: EnhancedTransaction[] = apiTransactions.transactions.map((tx: any) => ({
        id: tx.id,
        userId: userProfile.uid,
        recipientId: 'recipient_' + tx.id,
        recipientName: 'User ' + tx.id.slice(-3),
        amount: tx.amount,
        category: tx.category,
        timestamp: new Date(tx.date),
        status: tx.status.toLowerCase() as "completed" | "pending" | "flagged" | "cancelled",
        riskScore: Math.round(tx.risk_score * 100), // Convert to percentage
        riskLevel: (tx.risk_score < 0.3 ? 'low' : tx.risk_score < 0.7 ? 'medium' : 'high') as "low" | "medium" | "high",
        description: `${tx.category} transaction`,
        quantumAnalyzed: false
      }))
      
      setTransactions(enhancedTransactions)
      console.log('Using Q-Secure API transactions:', enhancedTransactions.length)
    } catch (apiError) {
      console.warn('Q-Secure API failed, using mock data:', apiError)
      
      // Final fallback to mock transactions
      const mockTransactions = generateMockTransactions(userProfile.uid, 25)
      setTransactions(mockTransactions)
      console.log('Using mock transactions:', mockTransactions.length)
    }
  }

  const loadQuantumInsights = async () => {
    try {
      const insights = await qsecureAPI.getQuantumInsights()
      setQuantumInsights(insights)
    } catch (error) {
      console.warn('Failed to load quantum insights:', error)
      setQuantumInsights({
        quantum_enabled: false,
        qubits_available: 0,
        message: 'Quantum features unavailable'
      })
    }
  }

  const loadApiHealth = async () => {
    try {
      const health = await qsecureAPI.getHealth()
      setApiHealth(health)
    } catch (error) {
      console.warn('API health check failed:', error)
      setApiHealth({ status: 'unavailable', fallback: true })
    }
  }

  const loadRiskThresholds = async () => {
    try {
      const thresholds = await qsecureAPI.getRiskThresholds()
      setRiskThresholds(thresholds)
    } catch (error) {
      console.warn('Failed to load risk thresholds:', error)
      setRiskThresholds({ low: 0.3, medium: 0.7, high: 0.85 })
    }
  }

  const analyzeTransactionSecurity = async (transaction: EnhancedTransaction, useQuantum = false) => {
    if (!userProfile?.uid) return

    // Update transaction state to show analyzing
    setTransactions(prev => prev.map(t => 
      t.id === transaction.id ? { ...t, analyzing: true } : t
    ))

    try {
      // Prepare transaction history for context
      const history = transactions
        .filter(t => t.id !== transaction.id && new Date(t.timestamp) < new Date(transaction.timestamp))
        .slice(-10)
        .map(t => ({
          amount: t.amount,
          category: t.category,
          date: t.timestamp.toString()
        }))

      const request: FraudCheckRequest = {
        user_id: userProfile.uid,
        transaction: {
          amount: transaction.amount,
          category: transaction.category,
          date: transaction.timestamp.toString()
        },
        history
      }

      let result: AnalysisResult

      if (useQuantum) {
        // Comprehensive analysis with both classical and quantum
        const [classical, quantum, insights] = await Promise.all([
          qsecureAPI.analyzeTransaction(request),
          qsecureAPI.triggerQuantumScan(request),
          qsecureAPI.getQuantumInsights()
        ])
        
        result = { classical, quantum, insights }
      } else {
        // Classical analysis only
        const classical = await analyzeTransaction(userProfile.uid, request.transaction, history)
        result = { classical }
      }

      // Update transaction with analysis result
      setTransactions(prev => prev.map(t => 
        t.id === transaction.id 
          ? { ...t, analysis: result, analyzing: false }
          : t
      ))
      
    } catch (error) {
      console.error('Analysis failed:', error)
      setTransactions(prev => prev.map(t => 
        t.id === transaction.id ? { ...t, analyzing: false } : t
      ))
    }
  }

  const getRiskBadge = (analysis: AnalysisResult) => {
    const riskScore = analysis.quantum?.risk_score || analysis.classical.risk_score
    const decision = analysis.quantum?.decision || analysis.classical.decision
    
    if (decision === 'FLAGGED' || riskScore > (riskThresholds?.high || 0.7)) {
      return <Badge variant="destructive" className="flex items-center gap-1">
        <AlertTriangle className="w-3 h-3" />
        High Risk
      </Badge>
    } else if (decision === 'ESCALATED' || riskScore > (riskThresholds?.medium || 0.4)) {
      return <Badge variant="secondary" className="flex items-center gap-1">
        <Clock className="w-3 h-3" />
        Review
      </Badge>
    } else {
      return <Badge variant="default" className="flex items-center gap-1">
        <CheckCircle className="w-3 h-3" />
        Approved
      </Badge>
    }
  }

  // Filter transactions based on search and filters
  useEffect(() => {
    let filtered = transactions

    // Apply search filter
    if (searchTerm) {
      filtered = filtered.filter(
        (transaction) =>
          transaction.recipientName.toLowerCase().includes(searchTerm.toLowerCase()) ||
          transaction.category.toLowerCase().includes(searchTerm.toLowerCase()) ||
          transaction.description?.toLowerCase().includes(searchTerm.toLowerCase())
      )
    }

    // Apply status filter
    if (statusFilter !== "all") {
      filtered = filtered.filter((transaction) => transaction.status === statusFilter)
    }

    // Apply risk filter
    if (riskFilter !== "all") {
      filtered = filtered.filter((transaction) => {
        if (!transaction.analysis) return riskFilter === "unanalyzed"
        const riskScore = transaction.analysis.quantum?.risk_score || transaction.analysis.classical.risk_score
        
        switch (riskFilter) {
          case "low":
            return riskScore <= (riskThresholds?.medium || 0.4)
          case "medium":
            return riskScore > (riskThresholds?.medium || 0.4) && riskScore <= (riskThresholds?.high || 0.7)
          case "high":
            return riskScore > (riskThresholds?.high || 0.7)
          case "analyzed":
            return transaction.analysis !== undefined
          case "unanalyzed":
            return transaction.analysis === undefined
          default:
            return true
        }
      })
    }

    setFilteredTransactions(filtered)
    setCurrentPage(1) // Reset to first page when filters change
  }, [transactions, searchTerm, statusFilter, riskFilter, riskThresholds])

  const paginatedTransactions = useMemo(() => {
    const startIndex = (currentPage - 1) * ITEMS_PER_PAGE
    return filteredTransactions.slice(startIndex, startIndex + ITEMS_PER_PAGE)
  }, [filteredTransactions, currentPage])

  const totalPages = Math.ceil(filteredTransactions.length / ITEMS_PER_PAGE)

  const stats = useMemo(() => {
    const analyzed = transactions.filter(t => t.analysis).length
    const flagged = transactions.filter(t => 
      t.analysis && (
        t.analysis.quantum?.decision === 'FLAGGED' || 
        t.analysis.classical.decision === 'FLAGGED'
      )
    ).length
    
    return {
      total: transactions.length,
      analyzed,
      flagged,
      pending: transactions.filter(t => t.status === 'pending').length
    }
  }, [transactions])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Loader2 className="w-8 h-8 animate-spin mr-2" />
        <span>Loading transaction history...</span>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Status Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-blue-500" />
              <div>
                <p className="text-sm text-muted-foreground">Total</p>
                <p className="text-2xl font-bold">{stats.total}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <Shield className="w-4 h-4 text-green-500" />
              <div>
                <p className="text-sm text-muted-foreground">Analyzed</p>
                <p className="text-2xl font-bold">{stats.analyzed}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-red-500" />
              <div>
                <p className="text-sm text-muted-foreground">Flagged</p>
                <p className="text-2xl font-bold">{stats.flagged}</p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <Clock className="w-4 h-4 text-yellow-500" />
              <div>
                <p className="text-sm text-muted-foreground">Pending</p>
                <p className="text-2xl font-bold">{stats.pending}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* API Status & Quantum Insights */}
      {(apiHealth || quantumInsights) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {apiHealth && (
            <Alert>
              <Shield className="w-4 h-4" />
              <AlertDescription>
                <strong>API Status:</strong> {apiHealth.status || 'Unknown'}
                {apiHealth.fallback && ' (Using fallback data)'}
              </AlertDescription>
            </Alert>
          )}
          
          {quantumInsights && quantumInsights.quantum_enabled && (
            <Alert>
              <Zap className="w-4 h-4" />
              <AlertDescription>
                <strong>Quantum Status:</strong> {quantumInsights.qubits_available} qubits available, 
                Circuit depth: {quantumInsights.circuit_depth}
              </AlertDescription>
            </Alert>
          )}
        </div>
      )}

      {/* Search and Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <History className="h-5 w-5" />
            Transaction History
            <Button 
              size="sm" 
              variant="outline" 
              onClick={loadAllData}
              className="ml-auto"
            >
              <RefreshCw className="w-4 h-4 mr-1" />
              Refresh
            </Button>
          </CardTitle>
          <CardDescription>
            Manage and analyze your transactions with Q-Secure&apos;s quantum-enhanced fraud detection
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col sm:flex-row gap-4 mb-6">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search transactions..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-9"
              />
            </div>
            <Select value={statusFilter} onValueChange={setStatusFilter}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="pending">Pending</SelectItem>
                <SelectItem value="flagged">Flagged</SelectItem>
              </SelectContent>
            </Select>
            <Select value={riskFilter} onValueChange={setRiskFilter}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Risk Level" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Risk</SelectItem>
                <SelectItem value="low">Low Risk</SelectItem>
                <SelectItem value="medium">Medium Risk</SelectItem>
                <SelectItem value="high">High Risk</SelectItem>
                <SelectItem value="analyzed">Analyzed</SelectItem>
                <SelectItem value="unanalyzed">Unanalyzed</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {paginatedTransactions.length === 0 ? (
            <div className="text-center py-12">
              <History className="mx-auto h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-semibold mb-2">No transactions found</h3>
              <p className="text-muted-foreground">
                {searchTerm || statusFilter !== "all" || riskFilter !== "all"
                  ? "Try adjusting your search or filters"
                  : "Your transaction history will appear here"}
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {paginatedTransactions.map((transaction) => (
                <Card key={transaction.id} className="hover:bg-gray-50 dark:hover:bg-gray-800">
                  <CardContent className="p-4">
                    <div className="flex justify-between items-start">
                      <div className="space-y-2 flex-1">
                        <div className="flex items-center gap-3">
                          <div>
                            <h3 className="font-semibold">{transaction.recipientName}</h3>
                            <p className="text-sm text-muted-foreground">{transaction.category}</p>
                          </div>
                          <Badge variant="outline">
                            {new Intl.NumberFormat('en-US', { 
                              style: 'currency', 
                              currency: 'USD' 
                            }).format(transaction.amount)}
                          </Badge>
                        </div>
                        
                        <p className="text-xs text-muted-foreground">
                          {new Date(transaction.timestamp).toLocaleString()}
                        </p>
                        
                        {transaction.description && (
                          <p className="text-sm">{transaction.description}</p>
                        )}
                      </div>

                      <div className="flex flex-col items-end gap-2 ml-4">
                        {transaction.analysis && getRiskBadge(transaction.analysis)}
                        
                        <div className="flex gap-2">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => analyzeTransactionSecurity(transaction, false)}
                            disabled={transaction.analyzing}
                          >
                            {transaction.analyzing ? (
                              <Loader2 className="w-4 h-4 animate-spin" />
                            ) : (
                              <Shield className="w-4 h-4" />
                            )}
                            Analyze
                          </Button>
                          
                          <Button
                            size="sm"
                            variant="outline"
                            className="bg-blue-50 border-blue-200 hover:bg-blue-100"
                            onClick={() => analyzeTransactionSecurity(transaction, true)}
                            disabled={transaction.analyzing || !quantumInsights?.quantum_enabled}
                          >
                            <Zap className="w-4 h-4 text-blue-500" />
                            Quantum
                          </Button>
                        </div>
                      </div>
                    </div>

                    {transaction.analysis && (
                      <div className="mt-4 pt-4 border-t space-y-2">
                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div>
                            <strong>Risk Score:</strong> {
                              ((transaction.analysis.quantum?.risk_score || transaction.analysis.classical.risk_score) * 100).toFixed(1)
                            }%
                          </div>
                          <div>
                            <strong>Confidence:</strong> {
                              ((transaction.analysis.quantum?.confidence || transaction.analysis.classical.confidence) * 100).toFixed(1)
                            }%
                          </div>
                          <div className="col-span-2">
                            <strong>Analysis:</strong> {transaction.analysis.quantum?.reasoning || transaction.analysis.classical.reasoning}
                          </div>
                        </div>
                        
                        {transaction.analysis.quantum && (
                          <Alert>
                            <Zap className="w-4 h-4" />
                            <AlertDescription>
                              <strong>Quantum Analysis:</strong> Enhanced detection using {transaction.analysis.insights?.qubits_available || 8} qubits
                              {transaction.analysis.quantum.quantum_analysis && (
                                <span className="block mt-1">
                                  Quantum Score: {transaction.analysis.quantum.quantum_analysis.quantum_score?.toFixed(3)}
                                </span>
                              )}
                            </AlertDescription>
                          </Alert>
                        )}
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between mt-6">
              <p className="text-sm text-muted-foreground">
                Showing {(currentPage - 1) * ITEMS_PER_PAGE + 1} to{" "}
                {Math.min(currentPage * ITEMS_PER_PAGE, filteredTransactions.length)} of{" "}
                {filteredTransactions.length} transactions
              </p>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage(currentPage - 1)}
                  disabled={currentPage === 1}
                >
                  Previous
                </Button>
                <span className="flex items-center px-3 text-sm">
                  Page {currentPage} of {totalPages}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setCurrentPage(currentPage + 1)}
                  disabled={currentPage === totalPages}
                >
                  Next
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
