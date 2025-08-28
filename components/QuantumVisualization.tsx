"use client"

import { useEffect, useState } from "react"
import { cn } from "@/lib/utils"

interface QuantumVisualizationProps {
  isActive?: boolean
  complexity?: "simple" | "complex"
}

export function QuantumVisualization({ isActive = false, complexity = "simple" }: QuantumVisualizationProps) {
  const [particles, setParticles] = useState<Array<{ id: number; x: number; y: number; delay: number }>>([])

  useEffect(() => {
    const particleCount = complexity === "complex" ? 12 : 6
    const newParticles = Array.from({ length: particleCount }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 100,
      delay: Math.random() * 2,
    }))
    setParticles(newParticles)
  }, [complexity])

  return (
    <div className="relative w-full h-32 bg-gradient-to-br from-quantum/5 to-primary/5 rounded-lg border border-quantum/20 overflow-hidden">
      {/* Quantum circuit background */}
      <div className="absolute inset-0 opacity-20">
        <svg className="w-full h-full" viewBox="0 0 200 100">
          {/* Horizontal lines */}
          <line x1="20" y1="25" x2="180" y2="25" stroke="currentColor" strokeWidth="1" className="text-quantum" />
          <line x1="20" y1="50" x2="180" y2="50" stroke="currentColor" strokeWidth="1" className="text-quantum" />
          <line x1="20" y1="75" x2="180" y2="75" stroke="currentColor" strokeWidth="1" className="text-quantum" />

          {/* Quantum gates */}
          <rect x="60" y="20" width="10" height="10" fill="currentColor" className="text-quantum" />
          <rect x="100" y="45" width="10" height="10" fill="currentColor" className="text-quantum" />
          <rect x="140" y="70" width="10" height="10" fill="currentColor" className="text-quantum" />

          {/* Connections */}
          <line x1="65" y1="25" x2="65" y2="50" stroke="currentColor" strokeWidth="1" className="text-quantum" />
          <line x1="105" y1="50" x2="105" y2="75" stroke="currentColor" strokeWidth="1" className="text-quantum" />
        </svg>
      </div>

      {/* Animated particles */}
      {isActive &&
        particles.map((particle) => (
          <div
            key={particle.id}
            className={cn("absolute w-2 h-2 bg-quantum rounded-full", "animate-pulse opacity-60")}
            style={{
              left: `${particle.x}%`,
              top: `${particle.y}%`,
              animationDelay: `${particle.delay}s`,
              animationDuration: "2s",
            }}
          />
        ))}

      {/* Quantum state indicator */}
      <div className="absolute bottom-2 right-2 flex items-center gap-1 text-xs text-quantum">
        <div className={cn("w-2 h-2 rounded-full", isActive ? "bg-quantum animate-pulse" : "bg-quantum/30")} />
        <span className="font-mono">{isActive ? "PROCESSING" : "STANDBY"}</span>
      </div>
    </div>
  )
}
