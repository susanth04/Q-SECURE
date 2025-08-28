"use client"

import { createContext, useContext, useState, useEffect, type ReactNode } from "react"
import type { RiskAnalysis } from "@/lib/mockData"
import { useQSecureAPI } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"

interface TransactionData {
  amount: number
  recipientId: string
  recipientName: string
  category: string
  timestamp: Date
}

interface RiskDetectionContextType {
  currentRisk: RiskAnalysis | null
  isProcessing: boolean
  lastTransaction: TransactionData | null
  updateRiskAnalysis: (risk: RiskAnalysis) => void
  processTransaction: (transaction: TransactionData, risk: RiskAnalysis) => Promise<void>
  clearRisk: () => void
}

const RiskDetectionContext = createContext<RiskDetectionContextType | undefined>(undefined)

export const useRiskDetection = () => {
  const context = useContext(RiskDetectionContext)
  if (!context) {
    throw new Error("useRiskDetection must be used within a RiskDetectionProvider")
  }
  return context
}

export const RiskDetectionProvider = ({ children }: { children: ReactNode }) => {
  const [currentRisk, setCurrentRisk] = useState<RiskAnalysis | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [lastTransaction, setLastTransaction] = useState<TransactionData | null>(null)
  const { toast } = useToast()

  // Simulate real-time risk monitoring
  useEffect(() => {
    if (currentRisk && !isProcessing) {
      // Simulate background risk monitoring updates
      const interval = setInterval(() => {
        if (Math.random() > 0.8) {
          // Occasionally update risk factors
          const updatedRisk = {
            ...currentRisk,
            factors: {
              ...currentRisk.factors,
              timeOfDay: Math.floor(Math.random() * 10) + 2,
            },
          }
          setCurrentRisk(updatedRisk)
        }
      }, 5000)

      return () => clearInterval(interval)
    }
  }, [currentRisk, isProcessing])

  const updateRiskAnalysis = (risk: RiskAnalysis) => {
    setCurrentRisk(risk)

    // Show real-time notifications based on risk level changes
    if (risk.level === "high" && (!currentRisk || currentRisk.level !== "high")) {
      toast({
        title: "High Risk Detected",
        description: "Transaction flagged for quantum analysis",
        variant: "destructive",
      })
    } else if (risk.needsQuantumScan && (!currentRisk || !currentRisk.needsQuantumScan)) {
      toast({
        title: "Quantum Scan Recommended",
        description: "Enhanced security analysis initiated",
        className: "border-quantum text-quantum",
      })
    }
  }

  const processTransaction = async (transaction: TransactionData, risk: RiskAnalysis): Promise<void> => {
    setIsProcessing(true)
    setLastTransaction(transaction)

    try {
      // Simulate quantum processing if needed
      if (risk.needsQuantumScan) {
        toast({
          title: "Quantum Analysis Started",
          description: "Deep fraud detection in progress...",
          className: "border-quantum text-quantum",
        })

        // Simulate quantum processing steps
        await new Promise((resolve) => setTimeout(resolve, 1000))

        toast({
          title: "Quantum Circuits Initialized",
          description: "Analyzing transaction patterns...",
          className: "border-quantum text-quantum",
        })

        await new Promise((resolve) => setTimeout(resolve, 1500))

        toast({
          title: "Quantum Analysis Complete",
          description: "Enhanced security verification finished",
          className: "border-quantum text-quantum",
        })

        await new Promise((resolve) => setTimeout(resolve, 500))
      } else {
        // Standard processing
        await new Promise((resolve) => setTimeout(resolve, 1500))
      }

      // Final transaction result
      if (risk.level === "high") {
        toast({
          title: "Transaction Flagged",
          description: "Transaction requires manual review",
          variant: "destructive",
        })
      } else if (risk.level === "medium") {
        toast({
          title: "Transaction Under Review",
          description: "Additional verification completed successfully",
          className: "border-warning text-warning",
        })
      } else {
        toast({
          title: "Transaction Approved",
          description: `$${transaction.amount.toLocaleString()} sent to ${transaction.recipientName}`,
          className: "border-success text-success",
        })
      }
    } finally {
      setIsProcessing(false)
    }
  }

  const clearRisk = () => {
    setCurrentRisk(null)
    setLastTransaction(null)
  }

  return (
    <RiskDetectionContext.Provider
      value={{
        currentRisk,
        isProcessing,
        lastTransaction,
        updateRiskAnalysis,
        processTransaction,
        clearRisk,
      }}
    >
      {children}
    </RiskDetectionContext.Provider>
  )
}
