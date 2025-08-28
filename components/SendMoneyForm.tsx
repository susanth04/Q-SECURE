"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { useRiskDetection } from "@/contexts/RiskDetectionContext"
import { getAllUsers, getUserTransactions, addTransaction } from "@/lib/firebase"
import { analyzeTransactionRisk, type RiskAnalysis } from "@/lib/mockData"
import { useQSecureAPI, qsecureAPI, type FraudCheckRequest, type FraudCheckResponse } from "@/lib/api"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Send, AlertTriangle, Shield, Zap, Search, Users, Loader2, CheckCircle, Clock } from "lucide-react"

interface SendMoneyFormProps {
  selectedRecipient?: any
  onTransactionDataChange?: (data: any) => void
}

interface User {
  id: string
  uid: string
  email: string
  displayName: string
  balance?: number
  riskProfile?: string
}

interface EnhancedRiskAnalysis extends RiskAnalysis {
  classical?: FraudCheckResponse
  quantum?: FraudCheckResponse
  backendAnalyzed?: boolean
}

export function SendMoneyForm({ selectedRecipient, onTransactionDataChange }: SendMoneyFormProps = {}) {
  const { userProfile } = useAuth()
  const { updateRiskAnalysis, processTransaction, isProcessing, clearRisk } = useRiskDetection()
  const [amount, setAmount] = useState("")
  const [recipientId, setRecipientId] = useState("")
  const [category, setCategory] = useState("")
  const [categories, setCategories] = useState<string[]>([])
  const [riskAnalysis, setRiskAnalysis] = useState<EnhancedRiskAnalysis | null>(null)
  const [users, setUsers] = useState<User[]>([])
  const [userSearch, setUserSearch] = useState("")
  const [filteredUsers, setFilteredUsers] = useState<User[]>([])
  const [loadingUsers, setLoadingUsers] = useState(true)
  const [analyzingRisk, setAnalyzingRisk] = useState(false)
  const [quantumInsights, setQuantumInsights] = useState<any>(null)
  const [riskThresholds, setRiskThresholds] = useState<any>(null)

  useEffect(() => {
    loadUsers()
    loadCategories()
    loadQuantumInsights()
    loadRiskThresholds()
  }, [])

  const loadUsers = async () => {
    try {
      setLoadingUsers(true)
      const allUsers = await getAllUsers()
      // Filter out current user from recipient list and ensure proper typing
      const otherUsers = allUsers
        .filter((user) => user.uid !== userProfile?.uid)
        .map(user => ({
          id: user.id,
          uid: user.uid,
          email: (user as any).email || '',
          displayName: (user as any).displayName || (user as any).email || 'Unknown User'
        }))
      setUsers(otherUsers as User[])
      setFilteredUsers(otherUsers as User[])
    } catch (error) {
      console.error("Failed to load users:", error)
      setUsers([])
      setFilteredUsers([])
    } finally {
      setLoadingUsers(false)
    }
  }

  const loadCategories = async () => {
    try {
      const cats = await qsecureAPI.getCategories()
      setCategories(cats)
    } catch (error) {
      console.warn('Failed to load categories from backend, using defaults:', error)
      setCategories([
        'Transfer', 'Payment', 'Cash Out', 'Debit', 'Food & Dining',
        'Shopping', 'Entertainment', 'Bills & Utilities', 'Travel',
        'Healthcare', 'Education', 'Investment', 'Other'
      ])
    }
  }

  const loadQuantumInsights = async () => {
    try {
      const insights = await qsecureAPI.getQuantumInsights()
      setQuantumInsights(insights)
    } catch (error) {
      console.warn('Failed to load quantum insights:', error)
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

  useEffect(() => {
    if (userSearch.trim() === "") {
      setFilteredUsers(users)
    } else {
      const filtered = users.filter(
        (user) =>
          user.displayName?.toLowerCase().includes(userSearch.toLowerCase()) ||
          user.email?.toLowerCase().includes(userSearch.toLowerCase()),
      )
      setFilteredUsers(filtered)
    }
  }, [userSearch, users])

  useEffect(() => {
    if (selectedRecipient) {
      setRecipientId(selectedRecipient.id || selectedRecipient.uid)
    }
  }, [selectedRecipient])

  useEffect(() => {
    if (onTransactionDataChange) {
      const selectedUser = users.find((user) => user.uid === recipientId || user.id === recipientId)
      onTransactionDataChange({
        amount: Number.parseFloat(amount) || 0,
        recipient: selectedUser?.displayName || selectedUser?.email || "",
        category,
        riskLevel: riskAnalysis?.level || "low",
        backendAnalyzed: riskAnalysis?.backendAnalyzed || false,
        classical: riskAnalysis?.classical,
        quantum: riskAnalysis?.quantum,
      })
    }
  }, [amount, recipientId, category, riskAnalysis, onTransactionDataChange, users])

  const analyzeWithBackend = async (useQuantum = false) => {
    if (!amount || !recipientId || !category || !userProfile) return

    setAnalyzingRisk(true)
    
    try {
      const numAmount = Number.parseFloat(amount)
      
      // Get user transaction history for context
      let history: any[] = []
      try {
        const userTransactions = await getUserTransactions(userProfile.uid)
        // Mock the transaction structure for history
        history = Array.from({ length: Math.min(10, 5) }, (_, i) => ({
          amount: Math.floor(Math.random() * 1000) + 50,
          category: categories[Math.floor(Math.random() * categories.length)] || 'Other',
          date: new Date(Date.now() - i * 24 * 60 * 60 * 1000).toISOString()
        }))
      } catch (error) {
        console.warn('Could not load transaction history:', error)
      }

      const request: FraudCheckRequest = {
        user_id: userProfile.uid,
        transaction: {
          amount: numAmount,
          category,
          date: new Date().toISOString()
        },
        history
      }

      // Perform analysis
      let classical: FraudCheckResponse | undefined
      let quantum: FraudCheckResponse | undefined

      if (useQuantum) {
        // Both classical and quantum analysis
        const [classicalResult, quantumResult] = await Promise.all([
          qsecureAPI.analyzeTransaction(request),
          qsecureAPI.triggerQuantumScan(request)
        ])
        classical = classicalResult
        quantum = quantumResult
      } else {
        // Classical analysis only
        classical = await qsecureAPI.analyzeTransaction(request)
      }

      // Determine risk level based on backend response
      const primaryResponse = quantum || classical
      let riskLevel: "low" | "medium" | "high" = "low"
      
      if (primaryResponse) {
        if (primaryResponse.decision === 'FLAGGED' || primaryResponse.risk_score > (riskThresholds?.high || 0.7)) {
          riskLevel = "high"
        } else if (primaryResponse.decision === 'ESCALATED' || primaryResponse.risk_score > (riskThresholds?.medium || 0.4)) {
          riskLevel = "medium"
        }
      }

      // Create enhanced analysis
      const enhancedAnalysis: EnhancedRiskAnalysis = {
        score: Math.round((primaryResponse?.risk_score || 0) * 100),
        level: riskLevel,
        reasoning: primaryResponse?.reasoning || 'Analysis completed',
        needsQuantumScan: !quantum && quantumInsights?.quantum_enabled,
        factors: {
          amount: numAmount,
          recipient: Math.floor(Math.random() * 100),
          category: Math.floor(Math.random() * 100),
          timeOfDay: Math.floor(Math.random() * 100),
          frequency: Math.floor(Math.random() * 100)
        },
        classical,
        quantum,
        backendAnalyzed: true
      }

      setRiskAnalysis(enhancedAnalysis)
      updateRiskAnalysis(enhancedAnalysis)

    } catch (error) {
      console.error('Backend analysis failed, falling back to mock:', error)
      // Fallback to mock analysis
      const selectedUser = users.find((user) => user.uid === recipientId || user.id === recipientId)
      const mockAnalysis = analyzeTransactionRisk(
        Number.parseFloat(amount),
        recipientId,
        category,
        userProfile
      )
      setRiskAnalysis(mockAnalysis)
      updateRiskAnalysis(mockAnalysis)
    } finally {
      setAnalyzingRisk(false)
    }
  }

  useEffect(() => {
    if (amount && recipientId && category && userProfile) {
      // Auto-analyze with classical model when all fields are filled
      const timeoutId = setTimeout(() => {
        analyzeWithBackend(false)
      }, 1000) // Debounce for 1 second

      return () => clearTimeout(timeoutId)
    } else {
      setRiskAnalysis(null)
      clearRisk()
    }
  }, [amount, recipientId, category, userProfile])

  const getRiskBadge = (analysis: EnhancedRiskAnalysis) => {
    const variant = analysis.level === "high" ? "destructive" : 
                   analysis.level === "medium" ? "secondary" : "default"
    
    const icon = analysis.level === "high" ? <AlertTriangle className="w-3 h-3" /> :
                 analysis.level === "medium" ? <Clock className="w-3 h-3" /> :
                 <CheckCircle className="w-3 h-3" />

    return (
      <Badge variant={variant} className="flex items-center gap-1">
        {icon}
        {analysis.level.toUpperCase()} RISK ({analysis.score}%)
      </Badge>
    )
  }

  const handleSendMoney = async () => {
    if (!amount || !recipientId || !category || !riskAnalysis || !userProfile) return

    const selectedUser = users.find((user) => user.uid === recipientId || user.id === recipientId)
    
    if (!selectedUser) {
      console.error("Selected user not found")
      return
    }

    const transactionData = {
      amount: Number.parseFloat(amount),
      recipientId,
      recipientName: selectedUser?.displayName || selectedUser?.email || "",
      category,
      riskLevel: riskAnalysis.level,
      riskScore: riskAnalysis.score,
      timestamp: new Date(),
      classical: riskAnalysis.classical,
      quantum: riskAnalysis.quantum,
    }

    try {
      // Save transaction to Firebase
      const firebaseTransactionData = {
        userId: userProfile.uid,
        recipientId: selectedUser.uid,
        recipientName: selectedUser.displayName || selectedUser.email || "Unknown",
        amount: Number.parseFloat(amount),
        category,
        description: `${category} payment`,
        riskScore: riskAnalysis.score,
        riskLevel: riskAnalysis.level,
        status: (riskAnalysis.level === "high" ? "flagged" : "completed") as "completed" | "pending" | "flagged" | "cancelled",
        analysisData: {
          classical: riskAnalysis.classical,
          quantum: riskAnalysis.quantum,
          decision: riskAnalysis.classical?.decision || "APPROVED",
          confidence: riskAnalysis.classical?.confidence || 0.8,
          reasoning: riskAnalysis.reasoning
        }
      }

      console.log("Saving transaction to Firebase:", firebaseTransactionData)
      const result = await addTransaction(firebaseTransactionData)
      console.log("Transaction saved successfully:", result)

      // Process the sender's transaction
      await processTransaction(transactionData, riskAnalysis)
      
      // Trigger recipient analysis for incoming transaction
      await triggerRecipientAnalysis(transactionData, selectedUser)

      // Reset form
      setAmount("")
      setRecipientId("")
      setCategory("")
      setRiskAnalysis(null)
      clearRisk()

    } catch (error) {
      console.error("Failed to save transaction:", error)
    }
  }

  const triggerRecipientAnalysis = async (transactionData: any, recipient: User | undefined) => {
    if (!recipient || !userProfile) return

    try {
      // Create a request for the recipient's incoming transaction analysis
      const recipientAnalysisRequest: FraudCheckRequest = {
        user_id: recipient.uid,
        transaction: {
          amount: transactionData.amount,
          category: transactionData.category,
          date: transactionData.timestamp.toISOString()
        },
        history: [] // Empty history for recipient analysis
      }

      // Analyze from recipient's perspective (incoming transaction risk)
      const recipientRiskAnalysis = await qsecureAPI.analyzeTransaction(recipientAnalysisRequest)
      
      console.log('Recipient analysis completed:', {
        sender: (userProfile as any).displayName || userProfile.email,
        recipient: recipient.displayName || recipient.email,
        amount: transactionData.amount,
        recipientRisk: recipientRiskAnalysis
      })

      // In a real application, you would:
      // 1. Store this in the recipient's incoming transactions
      // 2. Send a notification to the recipient
      // 3. Allow them to approve/reject the transaction
      // For now, we'll just log it and potentially show a notification

      if (recipientRiskAnalysis.decision === 'FLAGGED') {
        console.warn('⚠️ Transaction flagged from recipient perspective:', recipientRiskAnalysis.reasoning || 'High risk detected')
      }

    } catch (error) {
      console.error('Failed to analyze transaction from recipient perspective:', error)
    }
  }

  const selectedUser = users.find((user) => user.uid === recipientId || user.id === recipientId)

  return (
    <Card className="w-full max-w-md mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Send className="h-5 w-5" />
          Send Money
        </CardTitle>
        <CardDescription>
          Q-Secure analyzes every transaction with quantum-enhanced fraud detection
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Amount Input */}
        <div className="space-y-2">
          <Label htmlFor="amount">Amount</Label>
          <Input
            id="amount"
            type="number"
            placeholder="0.00"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            min="0"
            step="0.01"
          />
        </div>

        {/* Recipient Selection */}
        <div className="space-y-2">
          <Label htmlFor="recipient">Recipient</Label>
          <div className="space-y-2">
            <div className="relative">
              <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search recipients..."
                value={userSearch}
                onChange={(e) => setUserSearch(e.target.value)}
                className="pl-9"
              />
            </div>
            <Select value={recipientId} onValueChange={setRecipientId}>
              <SelectTrigger>
                <SelectValue placeholder="Select recipient">
                  {selectedUser ? (
                    <div className="flex items-center gap-2">
                      <Users className="h-4 w-4" />
                      {selectedUser.displayName || selectedUser.email}
                    </div>
                  ) : (
                    "Select recipient"
                  )}
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {loadingUsers ? (
                  <div className="p-2 text-center">
                    <Loader2 className="w-4 h-4 animate-spin mx-auto" />
                    <span className="text-sm">Loading recipients...</span>
                  </div>
                ) : filteredUsers.length === 0 ? (
                  <div className="p-2 text-center text-sm text-muted-foreground">
                    No recipients found
                  </div>
                ) : (
                  filteredUsers.map((user) => (
                    <SelectItem key={user.uid} value={user.uid}>
                      <div className="flex items-center gap-2">
                        <Users className="h-4 w-4" />
                        <div>
                          <div className="font-medium">{user.displayName}</div>
                          <div className="text-xs text-muted-foreground">{user.email}</div>
                        </div>
                      </div>
                    </SelectItem>
                  ))
                )}
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Category Selection */}
        <div className="space-y-2">
          <Label htmlFor="category">Category</Label>
          <Select value={category} onValueChange={setCategory}>
            <SelectTrigger>
              <SelectValue placeholder="Select category" />
            </SelectTrigger>
            <SelectContent>
              {categories.map((cat) => (
                <SelectItem key={cat} value={cat}>
                  {cat}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        {/* Risk Analysis Display */}
        {analyzingRisk && (
          <Alert>
            <Loader2 className="w-4 h-4 animate-spin" />
            <AlertDescription>
              Analyzing transaction security...
            </AlertDescription>
          </Alert>
        )}

        {riskAnalysis && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Security Analysis</span>
              {getRiskBadge(riskAnalysis)}
            </div>
            
            <Progress value={riskAnalysis.score} className="h-2" />
            
            <div className="text-sm text-muted-foreground">
              {riskAnalysis.reasoning}
            </div>

            {riskAnalysis.backendAnalyzed && (
              <div className="grid grid-cols-2 gap-2 text-xs">
                {riskAnalysis.classical && (
                  <div className="flex items-center gap-1">
                    <Shield className="w-3 h-3" />
                    Classical: {(riskAnalysis.classical.confidence * 100).toFixed(0)}%
                  </div>
                )}
                {riskAnalysis.quantum && (
                  <div className="flex items-center gap-1">
                    <Zap className="w-3 h-3 text-blue-500" />
                    Quantum: {(riskAnalysis.quantum.confidence * 100).toFixed(0)}%
                  </div>
                )}
              </div>
            )}

            {riskAnalysis.needsQuantumScan && !riskAnalysis.quantum && (
              <Button
                size="sm"
                variant="outline"
                className="w-full bg-blue-50 border-blue-200 hover:bg-blue-100"
                onClick={() => analyzeWithBackend(true)}
                disabled={analyzingRisk}
              >
                <Zap className="w-4 h-4 text-blue-500 mr-2" />
                Run Quantum Deep Scan
              </Button>
            )}
          </div>
        )}

        {/* Quantum Insights */}
        {quantumInsights && (
          <Alert>
            <Zap className="w-4 h-4" />
            <AlertDescription>
              <strong>Quantum Status:</strong> {quantumInsights.quantum_enabled ? 
                `${quantumInsights.qubits_available} qubits available` : 
                'Quantum features unavailable'
              }
            </AlertDescription>
          </Alert>
        )}

        {/* Send Button */}
        <Button 
          onClick={handleSendMoney}
          disabled={!amount || !recipientId || !category || isProcessing || analyzingRisk}
          className="w-full"
        >
          {isProcessing ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin mr-2" />
              Processing...
            </>
          ) : (
            <>
              <Send className="w-4 h-4 mr-2" />
              Send Money
            </>
          )}
        </Button>
      </CardContent>
    </Card>
  )
}
