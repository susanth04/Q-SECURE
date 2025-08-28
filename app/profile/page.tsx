"use client"

import type React from "react"

import { useState, useEffect } from "react"
import { useAuth } from "@/contexts/AuthContext"
import { Header } from "@/components/Header"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { PasswordChangeForm } from "@/components/PasswordChangeForm"
import { AccountDeletionForm } from "@/components/AccountDeletionForm"
import { ArrowLeft, User, Shield, Calendar, Camera, Mail } from "lucide-react"
import Link from "next/link"
import { getUserProfile, updateUserProfile, uploadProfilePicture } from "@/lib/firebase"

export default function ProfilePage() {
  const { user } = useAuth()
  const [profile, setProfile] = useState<any>(null)
  const [isEditing, setIsEditing] = useState(false)
  const [formData, setFormData] = useState({
    displayName: "",
    phone: "",
    address: "",
  })
  const [profilePicture, setProfilePicture] = useState("")

  useEffect(() => {
    if (user?.uid) {
      loadProfile()
    }
  }, [user])

  const loadProfile = async () => {
    if (user?.uid) {
      const profileData = await getUserProfile(user.uid)
      setProfile(profileData)
      setFormData({
        displayName: profileData?.displayName || "",
        phone: profileData?.phone || "",
        address: profileData?.address || "",
      })
      setProfilePicture(profileData?.profilePicture || "")
    }
  }

  const handleSave = async () => {
    if (user?.uid) {
      await updateUserProfile(user.uid, formData)
      setIsEditing(false)
      loadProfile()
    }
  }

  const handleProfilePictureChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file && user?.uid) {
      const url = await uploadProfilePicture(user.uid, file)
      setProfilePicture(url)
      await updateUserProfile(user.uid, { profilePicture: url })
    }
  }

  const getRiskBadgeColor = (riskProfile: string) => {
    switch (riskProfile) {
      case "low":
        return "bg-success text-success-foreground"
      case "medium":
        return "bg-warning text-warning-foreground"
      case "high":
        return "bg-destructive text-destructive-foreground"
      default:
        return "bg-secondary text-secondary-foreground"
    }
  }

  const getInitials = (name: string) => {
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="container mx-auto px-4 py-8">
        <div className="mb-6">
          <Link href="/dashboard">
            <Button variant="ghost" className="mb-4">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
          </Link>
          <h1 className="text-3xl font-bold text-foreground mb-2">Profile Settings</h1>
          <p className="text-muted-foreground">Manage your account information and security settings</p>
        </div>

        <Tabs defaultValue="profile" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="profile">Profile</TabsTrigger>
            <TabsTrigger value="security">Security</TabsTrigger>
            <TabsTrigger value="danger">Danger Zone</TabsTrigger>
          </TabsList>

          <TabsContent value="profile" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Profile Information */}
              <Card className="card-hover-subtle">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <User className="h-5 w-5" />
                    Profile Information
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="flex items-center gap-4">
                    <Avatar className="h-20 w-20">
                      <AvatarImage src={profilePicture || "/placeholder.svg"} />
                      <AvatarFallback className="text-lg">
                        {getInitials(formData.displayName || user?.email || "U")}
                      </AvatarFallback>
                    </Avatar>
                    <div>
                      <Label htmlFor="profilePicture" className="cursor-pointer">
                        <Button variant="outline" size="sm" asChild>
                          <span>
                            <Camera className="h-4 w-4 mr-2" />
                            Change Photo
                          </span>
                        </Button>
                      </Label>
                      <Input
                        id="profilePicture"
                        type="file"
                        accept="image/*"
                        onChange={handleProfilePictureChange}
                        className="hidden"
                      />
                      <p className="text-xs text-muted-foreground mt-1">JPG, PNG up to 5MB</p>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="displayName">Display Name</Label>
                    <Input
                      id="displayName"
                      value={formData.displayName}
                      onChange={(e) => setFormData({ ...formData, displayName: e.target.value })}
                      disabled={!isEditing}
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="email">Email</Label>
                    <div className="flex items-center gap-2">
                      <Input id="email" value={user?.email || ""} disabled />
                      {user?.emailVerified ? (
                        <Badge className="bg-success text-success-foreground">
                          <Mail className="h-3 w-3 mr-1" />
                          Verified
                        </Badge>
                      ) : (
                        <Badge variant="destructive">Unverified</Badge>
                      )}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="phone">Phone</Label>
                    <Input
                      id="phone"
                      value={formData.phone}
                      onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                      disabled={!isEditing}
                    />
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="address">Address</Label>
                    <Input
                      id="address"
                      value={formData.address}
                      onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                      disabled={!isEditing}
                    />
                  </div>

                  <div className="flex gap-2 pt-4">
                    {isEditing ? (
                      <>
                        <Button onClick={handleSave} className="btn-success">
                          Save Changes
                        </Button>
                        <Button variant="outline" onClick={() => setIsEditing(false)}>
                          Cancel
                        </Button>
                      </>
                    ) : (
                      <Button onClick={() => setIsEditing(true)}>Edit Profile</Button>
                    )}
                  </div>
                </CardContent>
              </Card>

              {/* Account Overview */}
              <Card className="card-hover-subtle">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Shield className="h-5 w-5" />
                    Account Overview
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <h4 className="font-medium">Risk Profile</h4>
                      <p className="text-sm text-muted-foreground">Current security assessment</p>
                    </div>
                    <Badge className={getRiskBadgeColor(profile?.riskProfile)}>{profile?.riskProfile || "New"}</Badge>
                  </div>

                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <h4 className="font-medium">Account Balance</h4>
                      <p className="text-sm text-muted-foreground">Available funds</p>
                    </div>
                    <span className="font-bold text-lg">${profile?.balance?.toLocaleString() || "10,000"}</span>
                  </div>

                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div className="flex items-center gap-2">
                      <Calendar className="h-4 w-4" />
                      <div>
                        <h4 className="font-medium">Member Since</h4>
                        <p className="text-sm text-muted-foreground">Account creation date</p>
                      </div>
                    </div>
                    <span className="text-sm">
                      {profile?.createdAt ? new Date(profile.createdAt.seconds * 1000).toLocaleDateString() : "Today"}
                    </span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="security" className="space-y-6">
            <PasswordChangeForm />
          </TabsContent>

          <TabsContent value="danger" className="space-y-6">
            <AccountDeletionForm />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}
