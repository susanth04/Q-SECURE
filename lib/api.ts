// Q-Secure API Integration Layer
import type { RiskAnalysis } from './mockData'
import { env, isAPIConfigured } from './env'

// API Configuration
const API_BASE = env.apiUrl

// Types for API requests/responses
export interface TransactionRequest {
  amount: number
  category: string
  date?: string
  subdivision?: string
}

export interface HistoricalTransaction {
  amount: number
  category: string
  date?: string
}

export interface FraudCheckRequest {
  user_id: string
  transaction: TransactionRequest
  history?: HistoricalTransaction[]
}

export interface FraudCheckResponse {
  user_id: string
  decision: 'APPROVED' | 'FLAGGED' | 'ESCALATED'
  risk_score: number
  confidence: number
  reasoning: string
  processing_time_ms: number
  model_used: string
  timestamp: string
  quantum_analysis?: {
    circuit_depth: number
    qubits_used: number
    quantum_score: number
    entanglement_measure: number
  }
}

export interface SystemHealthResponse {
  status: string
  classical_model_available: boolean
  quantum_model_available: boolean
  security_features_enabled: boolean
  uptime_seconds: number
  version: string
}

// API Client Class
class QSecureAPI {
  private baseUrl: string
  private timeout: number

  constructor(baseUrl: string = API_BASE, timeout: number = 30000) {
    this.baseUrl = baseUrl
    this.timeout = timeout
  }

  private async request<T>(
    endpoint: string, 
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), this.timeout)

    try {
      const response = await fetch(url, {
        ...options,
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      })

      clearTimeout(timeoutId)

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`)
      }

      return await response.json()
    } catch (error) {
      clearTimeout(timeoutId)
      if (error instanceof Error && error.name === 'AbortError') {
        throw new Error('Request timeout')
      }
      throw error
    }
  }

  // Analyze transaction for fraud
  async analyzeTransaction(request: FraudCheckRequest): Promise<FraudCheckResponse> {
    return this.request<FraudCheckResponse>('/analyze', {
      method: 'POST',
      body: JSON.stringify(request),
    })
  }

  // Get available transaction categories
  async getCategories(): Promise<string[]> {
    return this.request<string[]>('/categories')
  }

  // Get system health
  async getHealth(): Promise<SystemHealthResponse> {
    return this.request<SystemHealthResponse>('/health')
  }

  // Get risk thresholds
  async getRiskThresholds(): Promise<{ low: number; medium: number; high: number }> {
    return this.request<{ low: number; medium: number; high: number }>('/risk-thresholds')
  }

  // Get quantum insights
  async getQuantumInsights(): Promise<{
    quantum_enabled: boolean
    qubits_available: number
    circuit_depth: number
    entanglement_strength: number
    quantum_features: string[]
    processing_stats: Record<string, any>
  }> {
    return this.request('/quantum-insights')
  }

  // Trigger quantum deep scan with proper request format
  async triggerQuantumScan(request: FraudCheckRequest): Promise<FraudCheckResponse> {
    return this.request<FraudCheckResponse>('/quantum-scan', {
      method: 'POST',
      body: JSON.stringify(request),
    })
  }

  // Get all transactions
  async getTransactions(limit: number = 10): Promise<{
    transactions: any[]
    total_count: number
    page_size: number
  }> {
    return this.request(`/transactions?limit=${limit}`)
  }

  // Get user transactions
  async getUserTransactions(userId: string, limit: number = 10): Promise<{
    user_id: string
    transactions: any[]
    total_count: number
  }> {
    return this.request(`/user/${userId}/transactions?limit=${limit}`)
  }

  // Get system statistics
  async getSystemStats(): Promise<{
    total_transactions_processed: number
    fraud_detection_accuracy: number
    false_positive_rate: number
    average_processing_time_ms: number
    models_active: Record<string, boolean>
    daily_stats: Record<string, number>
    uptime_seconds: number
  }> {
    return this.request('/stats')
  }

  // Get model information
  async getModelInfo(): Promise<{
    classical_model: any
    quantum_model: any
    advanced_quantum_model: any
    thresholds: Record<string, number>
  }> {
    return this.request('/model-info')
  }
}

// Export singleton instance
export const qsecureAPI = new QSecureAPI()

// Helper function to convert mock risk analysis to API format
export function convertMockToAPI(mockAnalysis: RiskAnalysis): Partial<FraudCheckResponse> {
  let decision: 'APPROVED' | 'FLAGGED' | 'ESCALATED'
  
  if (mockAnalysis.level === 'high') {
    decision = 'FLAGGED'
  } else if (mockAnalysis.level === 'medium') {
    decision = 'ESCALATED'
  } else {
    decision = 'APPROVED'
  }

  return {
    decision,
    risk_score: mockAnalysis.score / 100,
    confidence: 0.85,
    reasoning: mockAnalysis.reasoning,
    processing_time_ms: Math.random() * 500 + 100,
    model_used: mockAnalysis.needsQuantumScan ? 'Quantum Deep Scan' : 'Classical Rules',
  }
}

// Hook for API calls with error handling
export function useQSecureAPI() {
  const analyzeTransactionWithFallback = async (
    userId: string,
    transaction: TransactionRequest,
    history: HistoricalTransaction[] = []
  ): Promise<FraudCheckResponse> => {
    try {
      // Try real API first
      return await qsecureAPI.analyzeTransaction({
        user_id: userId,
        transaction,
        history,
      })
    } catch (error) {
      console.warn('API call failed, using mock data:', error)
      
      // Fallback to mock analysis
      const { analyzeTransactionRisk } = await import('./mockData')
      const mockAnalysis = analyzeTransactionRisk(
        transaction.amount,
        userId,
        transaction.category,
        { uid: userId }
      )
      
      const mockResponse = convertMockToAPI(mockAnalysis)
      
      return {
        user_id: userId,
        decision: mockResponse.decision!,
        risk_score: mockResponse.risk_score!,
        confidence: mockResponse.confidence!,
        reasoning: mockResponse.reasoning!,
        processing_time_ms: mockResponse.processing_time_ms!,
        model_used: mockResponse.model_used!,
        timestamp: new Date().toISOString(),
      }
    }
  }

  return {
    analyzeTransaction: analyzeTransactionWithFallback,
    getHealth: qsecureAPI.getHealth.bind(qsecureAPI),
    getCategories: qsecureAPI.getCategories.bind(qsecureAPI),
    getRiskThresholds: qsecureAPI.getRiskThresholds.bind(qsecureAPI),
    getTransactions: qsecureAPI.getTransactions.bind(qsecureAPI),
    getUserTransactions: qsecureAPI.getUserTransactions.bind(qsecureAPI),
    getSystemStats: qsecureAPI.getSystemStats.bind(qsecureAPI),
    getModelInfo: qsecureAPI.getModelInfo.bind(qsecureAPI),
    getQuantumInsights: qsecureAPI.getQuantumInsights.bind(qsecureAPI),
    triggerQuantumScan: qsecureAPI.triggerQuantumScan.bind(qsecureAPI),
  }
}

// Environment configuration check
export function checkAPIConfiguration(): {
  isConfigured: boolean
  apiUrl: string
  environment: 'development' | 'production' | 'preview'
} {
  return {
    isConfigured: isAPIConfigured(),
    apiUrl: env.apiUrl,
    environment: env.environment,
  }
}
