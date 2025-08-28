"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { Clock, Users } from "lucide-react"

interface Recipient {
  id: string
  name: string
  email: string
  avatar?: string
  lastTransactionAmount: number
  lastTransactionDate: Date
}

const mockRecentRecipients: Recipient[] = [
  {
    id: "1",
    name: "Alice Johnson",
    email: "alice@example.com",
    lastTransactionAmount: 250,
    lastTransactionDate: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000),
  },
  {
    id: "2",
    name: "Bob Smith",
    email: "bob@example.com",
    lastTransactionAmount: 500,
    lastTransactionDate: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000),
  },
  {
    id: "3",
    name: "Carol Davis",
    email: "carol@example.com",
    lastTransactionAmount: 150,
    lastTransactionDate: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000),
  },
]

interface RecentRecipientsProps {
  onSelectRecipient: (recipient: Recipient) => void
}

export function RecentRecipients({ onSelectRecipient }: RecentRecipientsProps) {
  const getInitials = (name: string) => {
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
  }

  const formatDate = (date: Date) => {
    const now = new Date()
    const diffTime = Math.abs(now.getTime() - date.getTime())
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

    if (diffDays === 1) return "Yesterday"
    if (diffDays < 7) return `${diffDays} days ago`
    return date.toLocaleDateString()
  }

  return (
    <Card className="card-hover-subtle">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Clock className="h-5 w-5" />
          Recent Recipients
        </CardTitle>
      </CardHeader>
      <CardContent>
        {mockRecentRecipients.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            <Users className="h-12 w-12 mx-auto mb-4 opacity-50" />
            <p>No recent recipients</p>
            <p className="text-sm">Your recent transactions will appear here</p>
          </div>
        ) : (
          <div className="space-y-3">
            {mockRecentRecipients.map((recipient) => (
              <div
                key={recipient.id}
                className="flex items-center justify-between p-3 border rounded-lg hover:bg-muted/50 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <Avatar className="h-10 w-10">
                    <AvatarImage src={recipient.avatar || "/placeholder.svg"} />
                    <AvatarFallback className="text-sm">{getInitials(recipient.name)}</AvatarFallback>
                  </Avatar>
                  <div>
                    <p className="font-medium text-sm">{recipient.name}</p>
                    <p className="text-xs text-muted-foreground">{recipient.email}</p>
                    <p className="text-xs text-muted-foreground">
                      Last: ${recipient.lastTransactionAmount} • {formatDate(recipient.lastTransactionDate)}
                    </p>
                  </div>
                </div>
                <Button variant="outline" size="sm" onClick={() => onSelectRecipient(recipient)} className="text-xs">
                  Select
                </Button>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
