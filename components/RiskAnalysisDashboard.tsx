"use client"

import { useState, useEffect } from "react"
import { useRiskDetection } from "@/contexts/RiskDetectionContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { RiskMeter } from "@/components/RiskMeter"
import { DecisionFlow } from "@/components/DecisionFlow"
import { QuantumVisualization } from "@/components/QuantumVisualization"
import { Activity, Zap, Brain, TrendingUp, Shield, Wifi } from "lucide-react"

// Mock real-time data simulation
const generateMockRiskData = () => ({
  score: Math.floor(Math.random() * 100),
  level: ["low", "medium", "high"][Math.floor(Math.random() * 3)] as "low" | "medium" | "high",
  needsQuantumScan: Math.random() > 0.6,
  factors: {
    behavioral: Math.floor(Math.random() * 30),
    temporal: Math.floor(Math.random() * 20),
    network: Math.floor(Math.random() * 25),
    quantum: Math.floor(Math.random() * 25),
  },
  confidence: Math.floor(Math.random() * 40) + 60,
})

export function RiskAnalysisDashboard() {
  const { currentRisk, isProcessing, lastTransaction } = useRiskDetection()
  const [backgroundRisk, setBackgroundRisk] = useState(generateMockRiskData())
  const [lastUpdate, setLastUpdate] = useState(new Date())
  const [isLiveMonitoring, setIsLiveMonitoring] = useState(true)

  // Display current transaction risk or background monitoring
  const displayRisk = currentRisk || backgroundRisk

  // Simulate background monitoring when no active transaction
  useEffect(() => {
    if (!currentRisk && isLiveMonitoring) {
      const interval = setInterval(() => {
        setBackgroundRisk(generateMockRiskData())
        setLastUpdate(new Date())
      }, 8000)

      return () => clearInterval(interval)
    }
  }, [currentRisk, isLiveMonitoring])

  const handleQuantumScan = async () => {
    if (!currentRisk) return

    // This would trigger a quantum scan in a real implementation
    console.log("Quantum scan initiated for current transaction")
  }

  const getRiskBadgeVariant = (level: string) => {
    switch (level) {
      case "high":
        return "destructive"
      case "medium":
        return "secondary"
      default:
        return "default"
    }
  }

  return (
    <div className="space-y-6">
      {/* Main Risk Analysis Card */}
      <Card className="border-border/50">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="h-5 w-5 text-quantum" />
              <CardTitle>Risk Analysis</CardTitle>
              <div className="flex items-center gap-1 text-xs text-muted-foreground">
                <Wifi className="h-3 w-3" />
                <span>{currentRisk ? "Active Transaction" : "Live Monitoring"}</span>
              </div>
            </div>
            <Badge variant={getRiskBadgeVariant(displayRisk.level)}>{displayRisk.level.toUpperCase()} RISK</Badge>
          </div>
          <CardDescription>
            {currentRisk ? "Real-time analysis of current transaction" : "Quantum-enhanced fraud detection insights"}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Current Transaction Info */}
          {lastTransaction && currentRisk && (
            <div className="p-3 bg-primary/5 rounded-lg border border-primary/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium">Analyzing Transaction</p>
                  <p className="text-xs text-muted-foreground">
                    ${lastTransaction.amount.toLocaleString()} to {lastTransaction.recipientName}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-muted-foreground">{lastTransaction.category}</p>
                  <p className="text-xs text-muted-foreground">{lastTransaction.timestamp.toLocaleTimeString()}</p>
                </div>
              </div>
            </div>
          )}

          {/* Risk Meter */}
          <div className="text-center space-y-2">
            <RiskMeter score={displayRisk.score} level={displayRisk.level} animated={true} />
            <p className="text-sm text-muted-foreground">
              {currentRisk ? "Transaction Risk Score" : "System Risk Score"}: {displayRisk.score}/100
            </p>
          </div>

          {/* Risk Factors Breakdown */}
          <div className="space-y-3">
            <h4 className="font-medium text-sm">Risk Factors</h4>
            <div className="grid grid-cols-2 gap-3">
              <div className="flex justify-between items-center p-2 bg-muted/30 rounded">
                <span className="text-sm">Behavioral</span>
                <span className="text-sm font-medium">{displayRisk.factors.behavioral}pts</span>
              </div>
              <div className="flex justify-between items-center p-2 bg-muted/30 rounded">
                <span className="text-sm">Temporal</span>
                <span className="text-sm font-medium">{displayRisk.factors.temporal}pts</span>
              </div>
              <div className="flex justify-between items-center p-2 bg-muted/30 rounded">
                <span className="text-sm">Network</span>
                <span className="text-sm font-medium">{displayRisk.factors.network}pts</span>
              </div>
              <div className="flex justify-between items-center p-2 bg-muted/30 rounded">
                <span className="text-sm">Quantum</span>
                <span className="text-sm font-medium">{displayRisk.factors.quantum}pts</span>
              </div>
            </div>
          </div>

          {/* Confidence Level */}
          <div className="flex items-center justify-between p-3 bg-primary/5 rounded-lg border border-primary/20">
            <div className="flex items-center gap-2">
              <Brain className="h-4 w-4 text-primary" />
              <span className="text-sm font-medium">Analysis Confidence</span>
            </div>
            <span className="text-sm font-bold text-primary">{displayRisk.confidence}%</span>
          </div>

          {/* Quantum Scan Button */}
          {currentRisk?.needsQuantumScan && !isProcessing && (
            <Button
              onClick={handleQuantumScan}
              className="w-full bg-quantum hover:bg-quantum/90"
              disabled={isProcessing}
            >
              <Zap className="h-4 w-4 mr-2" />
              Initiate Quantum Deep Scan
            </Button>
          )}
        </CardContent>
      </Card>

      {/* Decision Flow Card */}
      <Card className="border-border/50">
        <CardHeader>
          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-primary" />
            <CardTitle className="text-lg">Analysis Pipeline</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <DecisionFlow
            riskLevel={displayRisk.level}
            isProcessing={isProcessing}
            needsQuantumScan={displayRisk.needsQuantumScan}
          />
        </CardContent>
      </Card>

      {/* Quantum Visualization Card */}
      <Card className="border-border/50">
        <CardHeader>
          <div className="flex items-center gap-2">
            <Shield className="h-5 w-5 text-quantum" />
            <CardTitle className="text-lg">Quantum Circuit</CardTitle>
          </div>
          <CardDescription>Real-time quantum processing visualization</CardDescription>
        </CardHeader>
        <CardContent>
          <QuantumVisualization
            isActive={isProcessing || displayRisk.needsQuantumScan}
            complexity={displayRisk.level === "high" ? "complex" : "simple"}
          />

          <div className="mt-4 flex items-center justify-between text-xs text-muted-foreground">
            <span>Last updated: {lastUpdate.toLocaleTimeString()}</span>
            <span className="flex items-center gap-1">
              <div className={`w-2 h-2 rounded-full animate-pulse ${isLiveMonitoring ? "bg-success" : "bg-muted"}`} />
              {isLiveMonitoring ? "Live monitoring active" : "Monitoring paused"}
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
