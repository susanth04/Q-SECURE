"use client"

import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { QuantumVisualization } from "@/components/QuantumVisualization"
import { Zap, Brain, Cpu, Activity, Shield, AlertTriangle } from "lucide-react"

interface QuantumScanResult {
  id: string
  timestamp: Date
  complexity: "simple" | "complex"
  duration: number
  confidence: number
  threats: string[]
  recommendations: string[]
}

export default function QuantumAnalysisPage() {
  const { userProfile, loading } = useAuth()
  const [isScanning, setIsScanning] = useState(false)
  const [scanProgress, setScanProgress] = useState(0)
  const [scanResults, setScanResults] = useState<QuantumScanResult[]>([])
  const [currentScan, setCurrentScan] = useState<QuantumScanResult | null>(null)

  useEffect(() => {
    // Load previous scan results
    const mockResults: QuantumScanResult[] = [
      {
        id: "scan-1",
        timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000),
        complexity: "complex",
        duration: 3.2,
        confidence: 94,
        threats: ["Unusual transaction pattern", "High-risk recipient"],
        recommendations: ["Enable 2FA", "Review transaction limits"],
      },
      {
        id: "scan-2",
        timestamp: new Date(Date.now() - 24 * 60 * 60 * 1000),
        complexity: "simple",
        duration: 1.8,
        confidence: 87,
        threats: ["Minor timing anomaly"],
        recommendations: ["Continue monitoring"],
      },
    ]
    setScanResults(mockResults)
  }, [])

  const startQuantumScan = async () => {
    setIsScanning(true)
    setScanProgress(0)

    // Simulate quantum scan progress
    const interval = setInterval(() => {
      setScanProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval)
          setIsScanning(false)

          // Generate scan result
          const result: QuantumScanResult = {
            id: `scan-${Date.now()}`,
            timestamp: new Date(),
            complexity: Math.random() > 0.5 ? "complex" : "simple",
            duration: Math.random() * 3 + 1,
            confidence: Math.floor(Math.random() * 20) + 80,
            threats: Math.random() > 0.7 ? ["Potential fraud pattern detected"] : [],
            recommendations: ["Continue monitoring", "Review security settings"],
          }

          setCurrentScan(result)
          setScanResults((prev) => [result, ...prev])
          return 100
        }
        return prev + Math.random() * 15
      })
    }, 200)
  }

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
            <p className="text-muted-foreground">Please sign in to access quantum analysis</p>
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
          <h1 className="text-3xl font-bold">Quantum Analysis Lab</h1>
          <p className="text-muted-foreground">Advanced quantum-enhanced security scanning</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-2 bg-quantum/10 text-quantum border-quantum/20">
          <Zap className="h-4 w-4" />
          Quantum Powered
        </Badge>
      </div>

      {/* Quantum Scanner */}
      <Card className="border-quantum/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Brain className="h-5 w-5 text-quantum" />
            Quantum Security Scanner
          </CardTitle>
          <CardDescription>Deep analysis using quantum computing algorithms</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Quantum Visualization */}
          <div className="bg-muted/30 rounded-lg p-6">
            <QuantumVisualization isActive={isScanning} complexity={isScanning ? "complex" : "simple"} />
          </div>

          {/* Scan Controls */}
          <div className="flex items-center justify-between">
            <div className="space-y-1">
              <p className="font-medium">Security Scan Status</p>
              <p className="text-sm text-muted-foreground">
                {isScanning ? "Quantum analysis in progress..." : "Ready to scan"}
              </p>
            </div>
            <Button onClick={startQuantumScan} disabled={isScanning} className="bg-quantum hover:bg-quantum/90">
              {isScanning ? (
                <>
                  <Activity className="h-4 w-4 mr-2 animate-spin" />
                  Scanning...
                </>
              ) : (
                <>
                  <Zap className="h-4 w-4 mr-2" />
                  Start Quantum Scan
                </>
              )}
            </Button>
          </div>

          {/* Scan Progress */}
          {isScanning && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Quantum Analysis Progress</span>
                <span>{Math.round(scanProgress)}%</span>
              </div>
              <Progress value={scanProgress} className="h-2" />
            </div>
          )}

          {/* Current Scan Result */}
          {currentScan && (
            <div className="p-4 bg-quantum/5 border border-quantum/20 rounded-lg">
              <div className="flex items-center justify-between mb-3">
                <h4 className="font-medium flex items-center gap-2">
                  <Shield className="h-4 w-4 text-quantum" />
                  Latest Scan Result
                </h4>
                <Badge variant="outline" className="text-quantum border-quantum/20">
                  {currentScan.confidence}% Confidence
                </Badge>
              </div>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-muted-foreground">Scan Duration</p>
                  <p className="font-medium">{currentScan.duration.toFixed(1)}s</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Complexity</p>
                  <p className="font-medium capitalize">{currentScan.complexity}</p>
                </div>
              </div>

              {currentScan.threats.length > 0 && (
                <div className="mt-3">
                  <p className="text-sm font-medium text-destructive mb-1">Threats Detected:</p>
                  <ul className="text-sm text-muted-foreground space-y-1">
                    {currentScan.threats.map((threat, i) => (
                      <li key={i} className="flex items-center gap-2">
                        <AlertTriangle className="h-3 w-3 text-destructive" />
                        {threat}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Scan History */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Cpu className="h-5 w-5" />
            Scan History
          </CardTitle>
          <CardDescription>Previous quantum analysis results</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {scanResults.map((result) => (
              <div key={result.id} className="flex items-center justify-between p-3 border rounded-lg">
                <div className="flex items-center gap-3">
                  <div
                    className={`w-3 h-3 rounded-full ${result.threats.length > 0 ? "bg-destructive" : "bg-success"}`}
                  />
                  <div>
                    <p className="font-medium text-sm">
                      {result.timestamp.toLocaleDateString()} {result.timestamp.toLocaleTimeString()}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {result.complexity} scan • {result.duration.toFixed(1)}s duration
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <Badge variant="outline" className="text-xs">
                    {result.confidence}% confidence
                  </Badge>
                  {result.threats.length > 0 && (
                    <p className="text-xs text-destructive mt-1">
                      {result.threats.length} threat{result.threats.length > 1 ? "s" : ""} found
                    </p>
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
