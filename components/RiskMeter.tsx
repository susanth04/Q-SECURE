"use client"

import { useEffect, useState } from "react"
import { cn } from "@/lib/utils"

interface RiskMeterProps {
  score: number
  level: "low" | "medium" | "high"
  animated?: boolean
}

export function RiskMeter({ score, level, animated = true }: RiskMeterProps) {
  const [displayScore, setDisplayScore] = useState(0)

  useEffect(() => {
    if (animated) {
      const timer = setTimeout(() => {
        setDisplayScore(score)
      }, 100)
      return () => clearTimeout(timer)
    } else {
      setDisplayScore(score)
    }
  }, [score, animated])

  const circumference = 2 * Math.PI * 45
  const strokeDasharray = circumference
  const strokeDashoffset = circumference - (displayScore / 100) * circumference

  const getColorClass = (level: string) => {
    switch (level) {
      case "high":
        return "stroke-destructive"
      case "medium":
        return "stroke-warning"
      default:
        return "stroke-success"
    }
  }

  const getGlowClass = (level: string) => {
    switch (level) {
      case "high":
        return "drop-shadow-[0_0_12px_rgb(239,68,68,0.6)]"
      case "medium":
        return "drop-shadow-[0_0_10px_rgb(245,158,11,0.5)]"
      default:
        return "drop-shadow-[0_0_8px_rgb(16,185,129,0.4)]"
    }
  }

  return (
    <div className="relative w-32 h-32 mx-auto animate-scale-in">
      <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
        {/* Background circle */}
        <circle cx="50" cy="50" r="45" stroke="currentColor" strokeWidth="8" fill="none" className="text-muted/20" />
        {/* Progress circle */}
        <circle
          cx="50"
          cy="50"
          r="45"
          stroke="currentColor"
          strokeWidth="8"
          fill="none"
          strokeDasharray={strokeDasharray}
          strokeDashoffset={strokeDashoffset}
          className={cn(getColorClass(level), getGlowClass(level), "transition-all duration-1000 ease-out")}
          strokeLinecap="round"
        />
      </svg>

      {/* Score display */}
      <div className="absolute inset-0 flex items-center justify-center">
        <div className="text-center">
          <div
            className={cn(
              "text-2xl font-bold smooth-transition",
              level === "high" ? "text-destructive" : level === "medium" ? "text-warning" : "text-success",
            )}
          >
            {Math.round(displayScore)}
          </div>
          <div className="text-xs text-muted-foreground">RISK</div>
        </div>
      </div>
    </div>
  )
}
