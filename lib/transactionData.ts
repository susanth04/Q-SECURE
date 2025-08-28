import { mockUsers } from "./mockData"

export interface Transaction {
  id: string
  userId: string
  recipientId: string
  recipientName: string
  amount: number
  category: string
  riskScore: number
  riskLevel: "low" | "medium" | "high"
  status: "completed" | "pending" | "flagged" | "cancelled"
  timestamp: Date
  description?: string
  quantumAnalyzed: boolean
}

// Generate realistic mock transaction history
export const generateMockTransactions = (userId: string, count = 20): Transaction[] => {
  const categories = [
    "Food & Dining",
    "Personal Spending",
    "Household & Utilities",
    "Travel",
    "Business & Professional",
    "Charity & Donations",
    "P2P (Peer-to-Peer)",
    "Government & Civic",
    "Investment",
    "Subscriptions & Entertainment",
  ]

  const transactions: Transaction[] = []

  for (let i = 0; i < count; i++) {
    const recipient = mockUsers[Math.floor(Math.random() * mockUsers.length)]
    const category = categories[Math.floor(Math.random() * categories.length)]
    const amount = Math.floor(Math.random() * 5000) + 10
    const riskScore = Math.floor(Math.random() * 100)

    let riskLevel: "low" | "medium" | "high"
    let status: "completed" | "pending" | "flagged" | "cancelled"

    if (riskScore >= 70) {
      riskLevel = "high"
      status = Math.random() > 0.7 ? "flagged" : "completed"
    } else if (riskScore >= 40) {
      riskLevel = "medium"
      status = Math.random() > 0.9 ? "pending" : "completed"
    } else {
      riskLevel = "low"
      status = "completed"
    }

    const daysAgo = Math.floor(Math.random() * 30)
    const timestamp = new Date()
    timestamp.setDate(timestamp.getDate() - daysAgo)
    timestamp.setHours(Math.floor(Math.random() * 24))
    timestamp.setMinutes(Math.floor(Math.random() * 60))

    transactions.push({
      id: `tx_${Date.now()}_${i}`,
      userId,
      recipientId: recipient.id,
      recipientName: recipient.name,
      amount,
      category,
      riskScore,
      riskLevel,
      status,
      timestamp,
      quantumAnalyzed: riskScore >= 40,
      description: `${category} payment to ${recipient.name}`,
    })
  }

  return transactions.sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime())
}

// Transaction filtering and sorting utilities
export const filterTransactions = (
  transactions: Transaction[],
  filters: {
    status?: string
    riskLevel?: string
    category?: string
    dateRange?: { start: Date; end: Date }
  },
) => {
  return transactions.filter((tx) => {
    if (filters.status && filters.status !== "all" && tx.status !== filters.status) return false
    if (filters.riskLevel && filters.riskLevel !== "all" && tx.riskLevel !== filters.riskLevel) return false
    if (filters.category && filters.category !== "all" && tx.category !== filters.category) return false
    if (filters.dateRange) {
      const txDate = new Date(tx.timestamp)
      if (txDate < filters.dateRange.start || txDate > filters.dateRange.end) return false
    }
    return true
  })
}

export const getTransactionStats = (transactions: Transaction[]) => {
  const total = transactions.length
  const completed = transactions.filter((tx) => tx.status === "completed").length
  const flagged = transactions.filter((tx) => tx.status === "flagged").length
  const pending = transactions.filter((tx) => tx.status === "pending").length

  const totalAmount = transactions.filter((tx) => tx.status === "completed").reduce((sum, tx) => sum + tx.amount, 0)

  const avgRiskScore = total > 0 ? transactions.reduce((sum, tx) => sum + tx.riskScore, 0) / total : 0

  return {
    total,
    completed,
    flagged,
    pending,
    totalAmount,
    avgRiskScore: Math.round(avgRiskScore),
  }
}
