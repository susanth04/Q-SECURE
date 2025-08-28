export interface MockUser {
  id: string
  name: string
  email: string
  balance: number
  riskProfile: "low" | "medium" | "high" | "new"
}

export const mockUsers: MockUser[] = [
  { id: "1", name: "Alice Johnson", email: "alice@example.com", balance: 5000, riskProfile: "low" },
  { id: "2", name: "Bob Smith", email: "bob@example.com", balance: 12000, riskProfile: "medium" },
  { id: "3", name: "Carol Davis", email: "carol@example.com", balance: 8500, riskProfile: "high" },
  { id: "4", name: "David Wilson", email: "david@example.com", balance: 3200, riskProfile: "new" },
  { id: "5", name: "Emma Brown", email: "emma@example.com", balance: 7800, riskProfile: "low" },
  { id: "6", name: "Frank Miller", email: "frank@example.com", balance: 15000, riskProfile: "medium" },
]

export interface RiskAnalysis {
  score: number
  level: "low" | "medium" | "high"
  reasoning: string
  needsQuantumScan: boolean
  factors: {
    amount: number
    recipient: number
    category: number
    timeOfDay: number
    frequency: number
  }
}

export function analyzeTransactionRisk(
  amount: number,
  recipientId: string,
  category: string,
  userProfile: any,
): RiskAnalysis {
  const recipient = mockUsers.find((u) => u.id === recipientId)
  let score = 0
  const factors = {
    amount: 0,
    recipient: 0,
    category: 0,
    timeOfDay: 0,
    frequency: 0,
  }

  // Amount-based risk (0-30 points)
  if (amount > 10000) {
    factors.amount = 30
  } else if (amount > 5000) {
    factors.amount = 20
  } else if (amount > 1000) {
    factors.amount = 10
  } else {
    factors.amount = 5
  }

  // Recipient risk (0-25 points)
  if (recipient) {
    switch (recipient.riskProfile) {
      case "high":
        factors.recipient = 25
        break
      case "medium":
        factors.recipient = 15
        break
      case "new":
        factors.recipient = 20
        break
      default:
        factors.recipient = 5
    }
  }

  // Category risk (0-20 points)
  const highRiskCategories = ["P2P (Peer-to-Peer)", "Investment", "Charity & Donations"]
  const mediumRiskCategories = ["Business & Professional", "Travel"]

  if (highRiskCategories.includes(category)) {
    factors.category = 20
  } else if (mediumRiskCategories.includes(category)) {
    factors.category = 10
  } else {
    factors.category = 5
  }

  // Time of day risk (0-10 points)
  const hour = new Date().getHours()
  if (hour < 6 || hour > 22) {
    factors.timeOfDay = 10
  } else {
    factors.timeOfDay = 2
  }

  // User profile risk (0-15 points)
  switch (userProfile?.riskProfile) {
    case "high":
      factors.frequency = 15
      break
    case "medium":
      factors.frequency = 10
      break
    case "new":
      factors.frequency = 12
      break
    default:
      factors.frequency = 3
  }

  score = factors.amount + factors.recipient + factors.category + factors.timeOfDay + factors.frequency

  let level: "low" | "medium" | "high"
  let reasoning: string
  let needsQuantumScan = false

  if (score >= 70) {
    level = "high"
    reasoning =
      "High-risk transaction detected. Multiple risk factors identified including large amount, high-risk recipient, or suspicious timing."
    needsQuantumScan = true
  } else if (score >= 40) {
    level = "medium"
    reasoning =
      "Medium-risk transaction. Some risk factors present. Quantum analysis recommended for enhanced security."
    needsQuantumScan = true
  } else {
    level = "low"
    reasoning = "Low-risk transaction. Standard security protocols sufficient."
  }

  return {
    score: Math.min(score, 100),
    level,
    reasoning,
    needsQuantumScan,
    factors,
  }
}
