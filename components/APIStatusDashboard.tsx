// API Status and Health Check Component
"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { CheckCircle, XCircle, AlertCircle, Wifi, WifiOff, Zap } from "lucide-react"
import { useQSecureAPI, checkAPIConfiguration } from "@/lib/api"

interface HealthStatus {
  status: string
  classical_model_available: boolean
  quantum_model_available: boolean
  security_features_enabled: boolean
  uptime_seconds: number
  version: string
}

interface QuantumInsights {
  quantum_available: boolean
  quantum_specs?: {
    num_qubits: number
    circuit_depth: number
    quantum_volume: number
    entanglement_measure: number
  }
  performance_metrics?: {
    quantum_advantage_score: number
    avg_execution_time: number
  }
}

export function APIStatusDashboard() {
  const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null)
  const [quantumInsights, setQuantumInsights] = useState<QuantumInsights | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [lastChecked, setLastChecked] = useState<Date | null>(null)
  const [error, setError] = useState<string | null>(null)
  
  const { getHealth } = useQSecureAPI()
  const apiConfig = checkAPIConfiguration()

  const checkBackendHealth = async () => {
    setIsLoading(true)
    setError(null)
    
    try {
      // Check health endpoint
      const health = await getHealth()
      setHealthStatus(health)
      
      // Try to get quantum insights
      try {
        const response = await fetch(`${apiConfig.apiUrl}/quantum-insights`)
        if (response.ok) {
          const insights = await response.json()
          setQuantumInsights(insights)
        }
      } catch (e) {
        console.warn("Quantum insights not available:", e)
      }
      
      setLastChecked(new Date())
    } catch (err) {
      setError(err instanceof Error ? err.message : "API connection failed")
      console.error("Health check failed:", err)
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    // Check health on mount
    checkBackendHealth()
    
    // Set up periodic health checks
    const interval = setInterval(checkBackendHealth, 30000) // Every 30 seconds
    
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (available: boolean) => {
    return available ? "text-green-500" : "text-red-500"
  }

  const getStatusIcon = (available: boolean) => {
    return available ? <CheckCircle className="h-4 w-4" /> : <XCircle className="h-4 w-4" />
  }

  return (
    <div className="space-y-4">
      {/* API Configuration */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Wifi className="h-5 w-5 text-blue-500" />
              <CardTitle>API Configuration</CardTitle>
            </div>
            <Badge variant={apiConfig.isConfigured ? "default" : "destructive"}>
              {apiConfig.environment}
            </Badge>
          </div>
          <CardDescription>Backend connection status and configuration</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm font-medium">API URL</p>
              <p className="text-xs text-muted-foreground font-mono">{apiConfig.apiUrl}</p>
            </div>
            <div>
              <p className="text-sm font-medium">Environment</p>
              <p className="text-xs text-muted-foreground">{apiConfig.environment}</p>
            </div>
          </div>
          
          <div className="flex items-center justify-between">
            <span className="text-sm">Backend Status</span>
            <div className="flex items-center gap-2">
              {healthStatus ? (
                <>
                  <CheckCircle className="h-4 w-4 text-green-500" />
                  <span className="text-sm text-green-500">Connected</span>
                </>
              ) : error ? (
                <>
                  <XCircle className="h-4 w-4 text-red-500" />
                  <span className="text-sm text-red-500">Disconnected</span>
                </>
              ) : (
                <>
                  <AlertCircle className="h-4 w-4 text-yellow-500" />
                  <span className="text-sm text-yellow-500">Checking...</span>
                </>
              )}
            </div>
          </div>

          <Button 
            onClick={checkBackendHealth} 
            disabled={isLoading}
            size="sm"
            className="w-full"
          >
            {isLoading ? "Checking..." : "Test Connection"}
          </Button>

          {lastChecked && (
            <p className="text-xs text-muted-foreground">
              Last checked: {lastChecked.toLocaleTimeString()}
            </p>
          )}
        </CardContent>
      </Card>

      {/* Health Status */}
      {healthStatus && (
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-green-500" />
              <CardTitle>Backend Health</CardTitle>
            </div>
            <CardDescription>Q-Secure backend system status</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="grid grid-cols-2 gap-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">Classical Model</span>
                <div className={`flex items-center gap-1 ${getStatusColor(healthStatus.classical_model_available)}`}>
                  {getStatusIcon(healthStatus.classical_model_available)}
                  <span className="text-sm">
                    {healthStatus.classical_model_available ? "Active" : "Offline"}
                  </span>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm">Quantum Model</span>
                <div className={`flex items-center gap-1 ${getStatusColor(healthStatus.quantum_model_available)}`}>
                  {getStatusIcon(healthStatus.quantum_model_available)}
                  <span className="text-sm">
                    {healthStatus.quantum_model_available ? "Active" : "Offline"}
                  </span>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm">Security Features</span>
                <div className={`flex items-center gap-1 ${getStatusColor(healthStatus.security_features_enabled)}`}>
                  {getStatusIcon(healthStatus.security_features_enabled)}
                  <span className="text-sm">
                    {healthStatus.security_features_enabled ? "Enabled" : "Disabled"}
                  </span>
                </div>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm">Uptime</span>
                <span className="text-sm font-medium">
                  {Math.floor(healthStatus.uptime_seconds / 3600)}h {Math.floor((healthStatus.uptime_seconds % 3600) / 60)}m
                </span>
              </div>
            </div>

            <div className="flex items-center justify-between border-t pt-3">
              <span className="text-sm">Version</span>
              <Badge variant="outline">{healthStatus.version}</Badge>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Quantum Insights */}
      {quantumInsights && (
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Zap className="h-5 w-5 text-purple-500" />
              <CardTitle>Quantum System</CardTitle>
            </div>
            <CardDescription>Advanced quantum fraud detection capabilities</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm">Quantum Available</span>
              <div className={`flex items-center gap-1 ${getStatusColor(quantumInsights.quantum_available)}`}>
                {getStatusIcon(quantumInsights.quantum_available)}
                <span className="text-sm">
                  {quantumInsights.quantum_available ? "Active" : "Classical Fallback"}
                </span>
              </div>
            </div>

            {quantumInsights.quantum_specs && (
              <div className="grid grid-cols-2 gap-3 border-t pt-3">
                <div>
                  <p className="text-xs text-muted-foreground">Qubits</p>
                  <p className="text-sm font-medium">{quantumInsights.quantum_specs.num_qubits}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Circuit Depth</p>
                  <p className="text-sm font-medium">{quantumInsights.quantum_specs.circuit_depth}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Quantum Volume</p>
                  <p className="text-sm font-medium">{quantumInsights.quantum_specs.quantum_volume}</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Entanglement</p>
                  <p className="text-sm font-medium">
                    {(quantumInsights.quantum_specs.entanglement_measure * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            )}

            {quantumInsights.performance_metrics && (
              <div className="border-t pt-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Quantum Advantage</span>
                  <span className="text-sm font-medium text-purple-600">
                    +{(quantumInsights.performance_metrics.quantum_advantage_score * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Error Display */}
      {error && (
        <Card className="border-destructive">
          <CardHeader>
            <div className="flex items-center gap-2">
              <WifiOff className="h-5 w-5 text-destructive" />
              <CardTitle className="text-destructive">Connection Error</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">{error}</p>
            <p className="text-xs text-muted-foreground mt-2">
              The app will use mock data for demonstration. Check your backend configuration and try again.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
