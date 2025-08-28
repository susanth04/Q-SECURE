// Environment configuration for Q-Secure
export interface EnvironmentConfig {
  apiUrl: string
  environment: 'development' | 'production' | 'preview'
  isProduction: boolean
  isPreview: boolean
  isDevelopment: boolean
}

// Get environment variables safely
function getEnvVar(key: string, defaultValue: string = ''): string {
  if (typeof window !== 'undefined') {
    // Client-side: try to get from window object if available
    return (window as any).__NEXT_DATA__?.env?.[key] || defaultValue
  }
  // Server-side: use process.env
  return (globalThis as any).process?.env?.[key] || defaultValue
}

// Create environment configuration
export function createEnvironmentConfig(): EnvironmentConfig {
  const nodeEnv = getEnvVar('NODE_ENV', 'development')
  const vercelEnv = getEnvVar('VERCEL_ENV', '')
  const apiUrl = getEnvVar('NEXT_PUBLIC_API_URL', 'http://localhost:8000')

  const isProduction = nodeEnv === 'production'
  const isPreview = vercelEnv === 'preview'
  const isDevelopment = !isProduction && !isPreview

  let environment: 'development' | 'production' | 'preview' = 'development'
  if (isProduction && !isPreview) {
    environment = 'production'
  } else if (isPreview) {
    environment = 'preview'
  }

  return {
    apiUrl,
    environment,
    isProduction,
    isPreview,
    isDevelopment,
  }
}

// Export singleton configuration
export const env = createEnvironmentConfig()

// Helper to check if API is configured
export function isAPIConfigured(): boolean {
  return env.apiUrl !== 'http://localhost:8000' || env.isDevelopment
}
