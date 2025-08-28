import { initializeApp } from "firebase/app"
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
  sendEmailVerification,
  updateProfile,
  reauthenticateWithCredential,
  EmailAuthProvider,
  updatePassword,
  deleteUser,
} from "firebase/auth"
import {
  getFirestore,
  doc,
  setDoc,
  getDoc,
  updateDoc,
  collection,
  addDoc,
  query,
  where,
  orderBy,
  getDocs,
  deleteDoc,
} from "firebase/firestore"

const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY || "demo-api-key",
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN || "demo-project.firebaseapp.com",
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID || "demo-project",
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET || "demo-project.appspot.com",
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID || "123456789",
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID || "1:123456789:web:abcdef123456",
  measurementId: process.env.NEXT_PUBLIC_FIREBASE_MEASUREMENT_ID || "G-XXXXXXXXXX",
}

const isFirebaseConfigured =
  process.env.NEXT_PUBLIC_FIREBASE_API_KEY &&
  process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN &&
  process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID

let app: any = null
let auth: any = null
let db: any = null

if (isFirebaseConfigured) {
  try {
    app = initializeApp(firebaseConfig)
    auth = getAuth(app)
    db = getFirestore(app)
  } catch (error) {
    console.warn("[v0] Firebase initialization failed:", error)
  }
}

export { auth, db }

export const signUp = async (email: string, password: string, userData: any) => {
  if (!isFirebaseConfigured) {
    // Mock authentication for demo
    console.log("[v0] Demo mode: Mock user signup", { email, userData })
    return {
      uid: `demo-${Date.now()}`,
      email,
      emailVerified: false,
      ...userData,
    }
  }

  const userCredential = await createUserWithEmailAndPassword(auth, email, password)
  const user = userCredential.user

  // Send email verification
  await sendEmailVerification(user)

  // Update display name
  if (userData.displayName) {
    await updateProfile(user, { displayName: userData.displayName })
  }

  // Create user profile in Firestore
  await setDoc(doc(db, "users", user.uid), {
    ...userData,
    email: user.email,
    emailVerified: false,
    createdAt: new Date(),
    balance: 10000, // Starting balance for demo
    riskProfile: "new",
    settings: {
      notifications: true,
      twoFactorAuth: false,
      theme: "light",
    },
  })

  return user
}

export const signIn = async (email: string, password: string) => {
  if (!isFirebaseConfigured) {
    // Mock authentication for demo
    console.log("[v0] Demo mode: Mock user signin", { email })
    return {
      user: {
        uid: `demo-${Date.now()}`,
        email,
        displayName: email.split("@")[0],
      },
    }
  }

  return await signInWithEmailAndPassword(auth, email, password)
}

export const logOut = async () => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock user logout")
    return Promise.resolve()
  }

  return await signOut(auth)
}

// User data functions
export const getUserProfile = async (uid: string) => {
  if (!isFirebaseConfigured) {
    // Return mock user profile for demo
    return {
      uid,
      email: "demo@example.com",
      displayName: "Demo User",
      balance: 10000,
      riskProfile: "low",
      createdAt: new Date(),
    }
  }

  const docRef = doc(db, "users", uid)
  const docSnap = await getDoc(docRef)
  return docSnap.exists() ? docSnap.data() : null
}

export const updateUserProfile = async (uid: string, updates: any) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock profile update", { uid, updates })
    return Promise.resolve()
  }

  const userRef = doc(db, "users", uid)
  return await updateDoc(userRef, {
    ...updates,
    updatedAt: new Date(),
  })
}

export const updateUserBalance = async (uid: string, newBalance: number) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock balance update", { uid, newBalance })
    return Promise.resolve()
  }

  const userRef = doc(db, "users", uid)
  return await updateDoc(userRef, {
    balance: newBalance,
    updatedAt: new Date(),
  })
}

export const getUserSettings = async (uid: string) => {
  if (!isFirebaseConfigured) {
    return {
      notifications: true,
      twoFactorAuth: false,
      theme: "light",
    }
  }

  const docRef = doc(db, "users", uid)
  const docSnap = await getDoc(docRef)
  const userData = docSnap.exists() ? docSnap.data() : null
  return userData?.settings || {}
}

export const updateUserSettings = async (uid: string, settings: any) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock settings update", { uid, settings })
    return Promise.resolve()
  }

  const userRef = doc(db, "users", uid)
  return await updateDoc(userRef, {
    settings,
    updatedAt: new Date(),
  })
}

// Transaction functions
export const addTransaction = async (transactionData: {
  userId: string;
  recipientId: string;
  recipientName: string;
  amount: number;
  category: string;
  description?: string;
  riskScore?: number;
  riskLevel?: "low" | "medium" | "high";
  status?: "completed" | "pending" | "flagged" | "cancelled";
  analysisData?: any;
}) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock transaction added", transactionData)
    return { id: `demo-tx-${Date.now()}` }
  }

  const transaction = {
    ...transactionData,
    timestamp: new Date(),
    id: `tx_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
    status: transactionData.status || "completed",
    riskScore: transactionData.riskScore || 0,
    riskLevel: transactionData.riskLevel || "low",
    quantumAnalyzed: false,
    type: "sent", // This user sent the money
  }

  const docRef = await addDoc(collection(db, "transactions"), transaction)
  
  // Also add the reciprocal transaction for the recipient
  const recipientTransaction = {
    ...transaction,
    id: `tx_${Date.now()}_${Math.random().toString(36).substr(2, 9)}_recv`,
    userId: transactionData.recipientId,
    recipientId: transactionData.userId,
    recipientName: "Sender", // Would be populated from user profile in real app
    type: "received", // This user received the money
  }

  await addDoc(collection(db, "transactions"), recipientTransaction)
  
  return { id: docRef.id, transactionId: transaction.id }
}

export const getUserTransactions = async (userId: string) => {
  if (!isFirebaseConfigured) {
    // Return mock data for demo mode
    const mockTransactions = [
      {
        id: "mock-1",
        userId,
        recipientId: "recipient-1",
        recipientName: "John Doe",
        amount: 250,
        category: "Personal Spending",
        description: "Lunch payment",
        riskScore: 15,
        riskLevel: "low",
        status: "completed",
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 24), // 1 day ago
        quantumAnalyzed: false,
        type: "sent"
      },
      {
        id: "mock-2",
        userId,
        recipientId: "recipient-2", 
        recipientName: "Jane Smith",
        amount: 500,
        category: "Business & Professional",
        description: "Service payment",
        riskScore: 35,
        riskLevel: "medium",
        status: "completed",
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 48), // 2 days ago
        quantumAnalyzed: true,
        type: "sent"
      },
      {
        id: "mock-3",
        userId,
        recipientId: "recipient-3",
        recipientName: "Bob Wilson",
        amount: 150,
        category: "Food & Dining",
        description: "Dinner split",
        riskScore: 8,
        riskLevel: "low",
        status: "completed",
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 72), // 3 days ago
        quantumAnalyzed: false,
        type: "received"
      }
    ]
    return mockTransactions
  }

  try {
    // Try with composite index first
    const q = query(collection(db, "transactions"), where("userId", "==", userId), orderBy("timestamp", "desc"))
    const querySnapshot = await getDocs(q)
    return querySnapshot.docs.map((doc) => ({ id: doc.id, ...doc.data() }))
  } catch (error) {
    console.warn("Composite index not available, falling back to simple query:", error)
    
    try {
      // Fallback: Just filter by userId without ordering
      const q = query(collection(db, "transactions"), where("userId", "==", userId))
      const querySnapshot = await getDocs(q)
      const transactions = querySnapshot.docs.map((doc) => ({ id: doc.id, ...doc.data() }))
      
      // Sort in JavaScript instead
      return transactions.sort((a: any, b: any) => {
        const aTime = a.timestamp?.toDate?.() || new Date(a.timestamp || 0)
        const bTime = b.timestamp?.toDate?.() || new Date(b.timestamp || 0)
        return bTime.getTime() - aTime.getTime()
      })
    } catch (fallbackError) {
      console.error("Firebase query failed completely:", fallbackError)
      return []
    }
  }
}

// Get transactions where user is the recipient (incoming transactions)
export const getUserIncomingTransactions = async (userId: string) => {
  if (!isFirebaseConfigured) {
    // Return mock incoming transactions for demo mode
    const mockIncomingTransactions = [
      {
        id: "incoming-1",
        userId,
        recipientId: userId,
        recipientName: "You",
        senderId: "sender-1",
        senderName: "Alice Johnson",
        amount: 300,
        category: "P2P (Peer-to-Peer)",
        description: "Rent payment",
        riskScore: 25,
        riskLevel: "low",
        status: "completed",
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 12), // 12 hours ago
        quantumAnalyzed: true,
        type: "received",
        analysisData: {
          decision: "APPROVED",
          confidence: 0.92,
          reasoning: "Low risk P2P transaction from known sender"
        }
      },
      {
        id: "incoming-2",
        userId,
        recipientId: userId,
        recipientName: "You",
        senderId: "sender-2",
        senderName: "Unknown Sender",
        amount: 1500,
        category: "Investment",
        description: "Investment return",
        riskScore: 65,
        riskLevel: "medium",
        status: "flagged",
        timestamp: new Date(Date.now() - 1000 * 60 * 60 * 2), // 2 hours ago
        quantumAnalyzed: true,
        type: "received",
        analysisData: {
          decision: "FLAGGED",
          confidence: 0.78,
          reasoning: "Medium risk: Large amount from unknown sender"
        }
      }
    ]
    return mockIncomingTransactions
  }

  try {
    const q = query(
      collection(db, "transactions"), 
      where("recipientId", "==", userId),
      where("type", "==", "received")
    )
    const querySnapshot = await getDocs(q)
    return querySnapshot.docs.map((doc) => ({ id: doc.id, ...doc.data() }))
  } catch (error) {
    console.warn("Failed to fetch incoming transactions:", error)
    return []
  }
}

// Account management functions
export const changePassword = async (currentPassword: string, newPassword: string) => {
  if (!isFirebaseConfigured || !auth?.currentUser) {
    console.log("[v0] Demo mode: Mock password change")
    return Promise.resolve()
  }

  const credential = EmailAuthProvider.credential(auth.currentUser.email!, currentPassword)
  await reauthenticateWithCredential(auth.currentUser, credential)
  return await updatePassword(auth.currentUser, newPassword)
}

export const deleteUserAccount = async (password: string) => {
  if (!isFirebaseConfigured || !auth?.currentUser) {
    console.log("[v0] Demo mode: Mock account deletion")
    return Promise.resolve()
  }

  const credential = EmailAuthProvider.credential(auth.currentUser.email!, password)
  await reauthenticateWithCredential(auth.currentUser, credential)
  await deleteDoc(doc(db, "users", auth.currentUser.uid))
  return await deleteUser(auth.currentUser)
}

export const uploadProfilePicture = async (uid: string, file: File) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock profile picture upload")
    return "https://placeholder.svg?height=100&width=100&query=profile"
  }

  return "https://placeholder.svg?height=100&width=100&query=profile"
}

export const getAllUsers = async () => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Returning empty users array")
    return []
  }

  const q = query(collection(db, "users"), orderBy("createdAt", "desc"))
  const querySnapshot = await getDocs(q)
  return querySnapshot.docs.map((doc) => ({
    id: doc.id,
    uid: doc.id,
    ...doc.data(),
  }))
}

export const searchUsers = async (searchTerm: string) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock user search")
    return []
  }

  const q = query(collection(db, "users"))
  const querySnapshot = await getDocs(q)
  const users = querySnapshot.docs.map((doc) => ({
    id: doc.id,
    uid: doc.id,
    displayName: doc.data().displayName || '',
    email: doc.data().email || '',
    ...doc.data(),
  }))

  return users.filter(
    (user) =>
      user.displayName?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      user.email?.toLowerCase().includes(searchTerm.toLowerCase()),
  )
}

export const getUserByEmail = async (email: string) => {
  if (!isFirebaseConfigured) {
    console.log("[v0] Demo mode: Mock user lookup by email")
    return null
  }

  const q = query(collection(db, "users"), where("email", "==", email))
  const querySnapshot = await getDocs(q)

  if (querySnapshot.empty) return null

  const doc = querySnapshot.docs[0]
  return { id: doc.id, uid: doc.id, ...doc.data() }
}

export const isFirebaseReady = isFirebaseConfigured
