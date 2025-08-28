"use client"

import { createContext, useContext, useEffect, useState, type ReactNode } from "react"
import { type User, onAuthStateChanged } from "firebase/auth"
import { auth, getUserProfile, isFirebaseReady } from "@/lib/firebase"

interface UserProfile {
  uid: string
  email: string
  name: string
  balance: number
  riskProfile: string
  createdAt: Date
  emailVerified?: boolean
}

interface AuthContextType {
  user: User | null
  userProfile: UserProfile | null
  loading: boolean
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  userProfile: null,
  loading: true,
  refreshUser: async () => {},
})

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider")
  }
  return context
}

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null)
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = async () => {
    if (auth?.currentUser) {
      await auth.currentUser.reload()
      const profile = await getUserProfile(auth.currentUser.uid)
      setUserProfile({
        ...profile,
        emailVerified: auth.currentUser.emailVerified,
      } as UserProfile)
    }
  }

  useEffect(() => {
    if (!isFirebaseReady || !auth) {
      console.log("[v0] Demo mode: Using mock authentication")
      // Set mock user for demo mode
      const mockUser = {
        uid: "demo-user-123",
        email: "demo@qsecure.com",
        displayName: "Demo User",
        emailVerified: true,
      } as User

      const mockProfile = {
        uid: "demo-user-123",
        email: "demo@qsecure.com",
        name: "Demo User",
        balance: 10000,
        riskProfile: "low",
        createdAt: new Date(),
        emailVerified: true,
      }

      setUser(mockUser)
      setUserProfile(mockProfile)
      setLoading(false)
      return
    }

    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      setUser(user)

      if (user) {
        const profile = await getUserProfile(user.uid)
        setUserProfile({
          ...profile,
          emailVerified: user.emailVerified,
        } as UserProfile)
      } else {
        setUserProfile(null)
      }

      setLoading(false)
    })

    return unsubscribe
  }, [])

  return <AuthContext.Provider value={{ user, userProfile, loading, refreshUser }}>{children}</AuthContext.Provider>
}
