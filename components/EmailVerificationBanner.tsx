"use client"

import { useState } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Mail, CheckCircle, AlertCircle } from "lucide-react"
import { sendEmailVerification } from "firebase/auth"
import { auth } from "@/lib/firebase"

export function EmailVerificationBanner() {
  const { user } = useAuth()
  const [sending, setSending] = useState(false)
  const [sent, setSent] = useState(false)

  if (!user || user.emailVerified) {
    return null
  }

  const handleResendVerification = async () => {
    if (!user || !auth) return

    setSending(true)
    try {
      await sendEmailVerification(user)
      setSent(true)
      setTimeout(() => setSent(false), 5000) // Hide success message after 5 seconds
    } catch (error) {
      console.error("Failed to send verification email:", error)
    } finally {
      setSending(false)
    }
  }

  return (
    <Alert className="mb-6 border-warning bg-warning/10">
      <AlertCircle className="h-4 w-4 text-warning" />
      <AlertDescription className="flex items-center justify-between w-full">
        <div className="flex items-center gap-2">
          <Mail className="h-4 w-4" />
          <span>Please verify your email address to access all features.</span>
        </div>
        <div className="flex items-center gap-2">
          {sent && (
            <div className="flex items-center gap-1 text-success text-sm">
              <CheckCircle className="h-3 w-3" />
              <span>Verification email sent!</span>
            </div>
          )}
          <Button
            variant="outline"
            size="sm"
            onClick={handleResendVerification}
            disabled={sending || sent}
            className="ml-2 bg-transparent"
          >
            {sending ? "Sending..." : "Resend Email"}
          </Button>
        </div>
      </AlertDescription>
    </Alert>
  )
}
