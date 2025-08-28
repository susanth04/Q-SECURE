"use client"

import type React from "react"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Trash2, AlertTriangle } from "lucide-react"
import { deleteUserAccount } from "@/lib/firebase"
import { useRouter } from "next/navigation"

export function AccountDeletionForm() {
  const [password, setPassword] = useState("")
  const [confirmText, setConfirmText] = useState("")
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")
  const router = useRouter()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")

    if (confirmText !== "DELETE") {
      setError("Please type 'DELETE' to confirm")
      return
    }

    setLoading(true)
    try {
      await deleteUserAccount(password)
      router.push("/")
    } catch (err: any) {
      setError(err.message || "Failed to delete account")
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="border-destructive/50 card-hover-subtle">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-destructive">
          <Trash2 className="h-5 w-5" />
          Delete Account
        </CardTitle>
      </CardHeader>
      <CardContent>
        <Alert variant="destructive" className="mb-4">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            <strong>Warning:</strong> This action cannot be undone. This will permanently delete your account and all
            associated data.
          </AlertDescription>
        </Alert>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="deletePassword">Enter your password to confirm</Label>
            <Input
              id="deletePassword"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="confirmDelete">Type "DELETE" to confirm</Label>
            <Input
              id="confirmDelete"
              type="text"
              value={confirmText}
              onChange={(e) => setConfirmText(e.target.value)}
              placeholder="DELETE"
              required
            />
          </div>

          {error && (
            <Alert variant="destructive">
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <Button type="submit" variant="destructive" disabled={loading || confirmText !== "DELETE"} className="w-full">
            {loading ? "Deleting Account..." : "Delete Account Permanently"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
