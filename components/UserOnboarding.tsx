"use client"

import type React from "react"

import { useState } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { updateUserProfile } from "@/lib/firebase"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Progress } from "@/components/ui/progress"
import { CheckCircle, User, Shield, Settings } from "lucide-react"

interface OnboardingStep {
  id: string
  title: string
  description: string
  icon: React.ReactNode
  completed: boolean
}

export function UserOnboarding() {
  const { userProfile, refreshUser } = useAuth()
  const [currentStep, setCurrentStep] = useState(0)
  const [loading, setLoading] = useState(false)
  const [formData, setFormData] = useState({
    preferredName: "",
    securityQuestion: "",
    securityAnswer: "",
    transactionLimit: "5000",
    notificationPreferences: "all",
  })

  const steps: OnboardingStep[] = [
    {
      id: "profile",
      title: "Complete Profile",
      description: "Add additional profile information",
      icon: <User className="h-5 w-5" />,
      completed: false,
    },
    {
      id: "security",
      title: "Security Setup",
      description: "Set up security questions and preferences",
      icon: <Shield className="h-5 w-5" />,
      completed: false,
    },
    {
      id: "preferences",
      title: "Account Preferences",
      description: "Configure your account settings",
      icon: <Settings className="h-5 w-5" />,
      completed: false,
    },
    {
      id: "complete",
      title: "Setup Complete",
      description: "Your account is ready to use",
      icon: <CheckCircle className="h-5 w-5" />,
      completed: false,
    },
  ]

  const handleNext = async () => {
    if (currentStep < steps.length - 1) {
      setLoading(true)
      try {
        // Save current step data
        await updateUserProfile(userProfile?.uid!, {
          ...formData,
          onboardingStep: currentStep + 1,
          onboardingCompleted: currentStep === steps.length - 2,
        })
        await refreshUser()
        setCurrentStep(currentStep + 1)
      } catch (error) {
        console.error("Failed to update profile:", error)
      } finally {
        setLoading(false)
      }
    }
  }

  const handleSkip = () => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(currentStep + 1)
    }
  }

  const progress = ((currentStep + 1) / steps.length) * 100

  if (!userProfile || userProfile.onboardingCompleted) {
    return null
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-background to-muted p-4">
      <div className="w-full max-w-2xl space-y-6">
        <div className="text-center space-y-2">
          <h1 className="text-2xl font-bold">Welcome to Q-Secure!</h1>
          <p className="text-muted-foreground">Let's set up your account in a few simple steps</p>
        </div>

        <div className="space-y-4">
          <Progress value={progress} className="h-2" />
          <div className="flex justify-between text-sm text-muted-foreground">
            <span>
              Step {currentStep + 1} of {steps.length}
            </span>
            <span>{Math.round(progress)}% Complete</span>
          </div>
        </div>

        <Card>
          <CardHeader>
            <div className="flex items-center gap-3">
              {steps[currentStep].icon}
              <div>
                <CardTitle>{steps[currentStep].title}</CardTitle>
                <CardDescription>{steps[currentStep].description}</CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            {currentStep === 0 && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="preferredName">Preferred Name</Label>
                  <Input
                    id="preferredName"
                    placeholder="How would you like to be addressed?"
                    value={formData.preferredName}
                    onChange={(e) => setFormData({ ...formData, preferredName: e.target.value })}
                  />
                </div>
              </div>
            )}

            {currentStep === 1 && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="securityQuestion">Security Question</Label>
                  <Select
                    value={formData.securityQuestion}
                    onValueChange={(value) => setFormData({ ...formData, securityQuestion: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Choose a security question" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="pet">What was the name of your first pet?</SelectItem>
                      <SelectItem value="school">What was the name of your elementary school?</SelectItem>
                      <SelectItem value="city">In what city were you born?</SelectItem>
                      <SelectItem value="mother">What is your mother's maiden name?</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="securityAnswer">Security Answer</Label>
                  <Input
                    id="securityAnswer"
                    type="password"
                    placeholder="Enter your answer"
                    value={formData.securityAnswer}
                    onChange={(e) => setFormData({ ...formData, securityAnswer: e.target.value })}
                  />
                </div>
              </div>
            )}

            {currentStep === 2 && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="transactionLimit">Daily Transaction Limit</Label>
                  <Select
                    value={formData.transactionLimit}
                    onValueChange={(value) => setFormData({ ...formData, transactionLimit: value })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="1000">$1,000</SelectItem>
                      <SelectItem value="5000">$5,000</SelectItem>
                      <SelectItem value="10000">$10,000</SelectItem>
                      <SelectItem value="25000">$25,000</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="notifications">Notification Preferences</Label>
                  <Select
                    value={formData.notificationPreferences}
                    onValueChange={(value) => setFormData({ ...formData, notificationPreferences: value })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">All notifications</SelectItem>
                      <SelectItem value="important">Important only</SelectItem>
                      <SelectItem value="none">None</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            )}

            {currentStep === 3 && (
              <div className="text-center space-y-4">
                <CheckCircle className="h-16 w-16 text-success mx-auto" />
                <div>
                  <h3 className="text-lg font-semibold">Setup Complete!</h3>
                  <p className="text-muted-foreground">Your Q-Secure account is now ready to use.</p>
                </div>
              </div>
            )}

            <div className="flex justify-between pt-4">
              {currentStep > 0 && currentStep < steps.length - 1 && (
                <Button variant="outline" onClick={() => setCurrentStep(currentStep - 1)}>
                  Back
                </Button>
              )}
              {currentStep < steps.length - 2 && (
                <div className="flex gap-2 ml-auto">
                  <Button variant="ghost" onClick={handleSkip}>
                    Skip
                  </Button>
                  <Button onClick={handleNext} disabled={loading}>
                    {loading ? "Saving..." : "Next"}
                  </Button>
                </div>
              )}
              {currentStep === steps.length - 2 && (
                <Button onClick={handleNext} disabled={loading} className="ml-auto">
                  {loading ? "Finishing..." : "Complete Setup"}
                </Button>
              )}
              {currentStep === steps.length - 1 && (
                <Button onClick={() => (window.location.href = "/dashboard")} className="ml-auto">
                  Go to Dashboard
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
