"use client"

import { useEffect, useState } from "react"
import { cn } from "@/lib/utils"
import { Brain, Zap, CheckCircle, AlertTriangle, XCircle } from "lucide-react"

interface DecisionFlowProps {
  riskLevel: "low" | "medium" | "high"
  isProcessing?: boolean
  needsQuantumScan?: boolean
}

export function DecisionFlow({ riskLevel, isProcessing = false, needsQuantumScan = false }: DecisionFlowProps) {
  const [currentStep, setCurrentStep] = useState(0)
  const [isComplete, setIsComplete] = useState(false)

  useEffect(() => {
    if (isProcessing) {
      setCurrentStep(0)
      setIsComplete(false)

      const steps = needsQuantumScan ? [0, 1, 2, 3] : [0, 3]
      let stepIndex = 0

      const timer = setInterval(
        () => {
          stepIndex++
          if (stepIndex < steps.length) {
            setCurrentStep(steps[stepIndex])
          } else {
            setIsComplete(true)
            clearInterval(timer)
          }
        },
        needsQuantumScan ? 1000 : 800,
      )

      return () => clearInterval(timer)
    }
  }, [isProcessing, needsQuantumScan])

  const steps = [
    {
      id: 0,
      label: "Classical Analysis",
      icon: Brain,
      description: "ML algorithms analyze transaction patterns",
    },
    {
      id: 1,
      label: "Quantum Initialization",
      icon: Zap,
      description: "Quantum circuits prepared for deep analysis",
    },
    {
      id: 2,
      label: "Quantum Processing",
      icon: Zap,
      description: "Quantum algorithms detect complex fraud patterns",
    },
    {
      id: 3,
      label: "Final Decision",
      icon: riskLevel === "high" ? XCircle : riskLevel === "medium" ? AlertTriangle : CheckCircle,
      description: "Security decision rendered",
    },
  ]

  const getStepStatus = (stepId: number) => {
    if (isComplete) return "complete"
    if (currentStep === stepId && isProcessing) return "active"
    if (currentStep > stepId) return "complete"
    return "pending"
  }

  const getStepColor = (stepId: number, status: string) => {
    if (stepId === 3 && status === "complete") {
      switch (riskLevel) {
        case "high":
          return "text-destructive border-destructive bg-destructive/10"
        case "medium":
          return "text-warning border-warning bg-warning/10"
        default:
          return "text-success border-success bg-success/10"
      }
    }

    switch (status) {
      case "active":
        return "text-quantum border-quantum bg-quantum/10 animate-pulse"
      case "complete":
        return "text-primary border-primary bg-primary/10"
      default:
        return "text-muted-foreground border-muted bg-muted/10"
    }
  }

  const visibleSteps = needsQuantumScan ? steps : [steps[0], steps[3]]

  return (
    <div className="space-y-4">
      <h4 className="font-medium text-sm text-muted-foreground">Decision Flow</h4>

      <div className="space-y-3">
        {visibleSteps.map((step, index) => {
          const status = getStepStatus(step.id)
          const Icon = step.icon

          return (
            <div key={step.id} className="flex items-start gap-3">
              {/* Step indicator */}
              <div
                className={cn(
                  "flex items-center justify-center w-8 h-8 rounded-full border-2 transition-all duration-500",
                  getStepColor(step.id, status),
                )}
              >
                <Icon className="w-4 h-4" />
              </div>

              {/* Step content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <p
                    className={cn(
                      "text-sm font-medium transition-colors duration-500",
                      status === "complete"
                        ? "text-foreground"
                        : status === "active"
                          ? "text-quantum"
                          : "text-muted-foreground",
                    )}
                  >
                    {step.label}
                  </p>
                  {status === "active" && (
                    <div className="flex space-x-1">
                      <div className="w-1 h-1 bg-quantum rounded-full animate-bounce" />
                      <div
                        className="w-1 h-1 bg-quantum rounded-full animate-bounce"
                        style={{ animationDelay: "0.1s" }}
                      />
                      <div
                        className="w-1 h-1 bg-quantum rounded-full animate-bounce"
                        style={{ animationDelay: "0.2s" }}
                      />
                    </div>
                  )}
                </div>
                <p className="text-xs text-muted-foreground mt-1">{step.description}</p>
              </div>

              {/* Connector line */}
              {index < visibleSteps.length - 1 && <div className="absolute left-4 mt-8 w-px h-6 bg-border" />}
            </div>
          )
        })}
      </div>
    </div>
  )
}
