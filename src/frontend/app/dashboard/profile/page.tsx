'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  User, 
  Mail, 
  Phone, 
  MapPin, 
  Building2,
  Briefcase,
  CreditCard,
  Calendar,
  Camera,
  Save
} from 'lucide-react'

export default function ProfilePage() {
  const [isEditing, setIsEditing] = useState(false)
  const [isSaving, setIsSaving] = useState(false)
  const [profile, setProfile] = useState({
    fullName: 'Vaibhav Kumar',
    email: 'vaibhav@example.com',
    phone: '+91 98765 43210',
    dateOfBirth: '1990-05-15',
    address: '123, Tech Park, Bangalore',
    city: 'Bangalore',
    state: 'Karnataka',
    zipCode: '560001',
    employmentType: 'Salaried',
    companyName: 'Tech Solutions Ltd',
    annualIncome: '1500000',
    panNumber: 'ABCDE1234F',
    aadharNumber: 'XXXX XXXX 1234',
  })

  const handleSave = async () => {
    setIsSaving(true)
    await new Promise(resolve => setTimeout(resolve, 1500))
    setIsSaving(false)
    setIsEditing(false)
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">Profile</h1>
          <p className="text-slate-400">Manage your personal information</p>
        </div>
        <button
          onClick={() => isEditing ? handleSave() : setIsEditing(true)}
          disabled={isSaving}
          className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-xl text-sm font-medium text-white hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {isSaving ? (
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
              className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full"
            />
          ) : (
            <>
              {isEditing ? <Save className="w-4 h-4" /> : <User className="w-4 h-4" />}
              {isEditing ? 'Save Changes' : 'Edit Profile'}
            </>
          )}
        </button>
      </div>

      {/* Profile Header Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card"
      >
        <div className="flex items-center gap-6">
          <div className="relative">
            <div className="w-24 h-24 rounded-full bg-gradient-to-br from-purple-500 to-blue-500 flex items-center justify-center text-3xl font-bold text-white">
              VK
            </div>
            {isEditing && (
              <button className="absolute bottom-0 right-0 w-8 h-8 bg-slate-800 rounded-full flex items-center justify-center border-2 border-slate-700">
                <Camera className="w-4 h-4 text-white" />
              </button>
            )}
          </div>
          <div>
            <h2 className="text-2xl font-bold text-white">{profile.fullName}</h2>
            <p className="text-slate-400">{profile.email}</p>
            <div className="flex gap-2 mt-3">
              <span className="px-3 py-1 bg-emerald-500/20 text-emerald-400 rounded-full text-xs font-medium">
                Verified
              </span>
              <span className="px-3 py-1 bg-blue-500/20 text-blue-400 rounded-full text-xs font-medium">
                Premium User
              </span>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Personal Information */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <User className="w-5 h-5 text-purple-400" />
          Personal Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm text-slate-400 mb-2">Full Name</label>
            <input
              type="text"
              value={profile.fullName}
              onChange={(e) => setProfile({ ...profile, fullName: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Email</label>
            <input
              type="email"
              value={profile.email}
              disabled
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Phone</label>
            <input
              type="tel"
              value={profile.phone}
              onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Date of Birth</label>
            <input
              type="date"
              value={profile.dateOfBirth}
              onChange={(e) => setProfile({ ...profile, dateOfBirth: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
        </div>
      </motion.div>

      {/* Address */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <MapPin className="w-5 h-5 text-blue-400" />
          Address
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="md:col-span-2">
            <label className="block text-sm text-slate-400 mb-2">Street Address</label>
            <input
              type="text"
              value={profile.address}
              onChange={(e) => setProfile({ ...profile, address: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">City</label>
            <input
              type="text"
              value={profile.city}
              onChange={(e) => setProfile({ ...profile, city: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">State</label>
            <input
              type="text"
              value={profile.state}
              onChange={(e) => setProfile({ ...profile, state: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">ZIP Code</label>
            <input
              type="text"
              value={profile.zipCode}
              onChange={(e) => setProfile({ ...profile, zipCode: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
        </div>
      </motion.div>

      {/* Employment */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Briefcase className="w-5 h-5 text-emerald-400" />
          Employment Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm text-slate-400 mb-2">Employment Type</label>
            <select
              value={profile.employmentType}
              onChange={(e) => setProfile({ ...profile, employmentType: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            >
              <option>Salaried</option>
              <option>Self-Employed</option>
              <option>Business Owner</option>
              <option>Freelancer</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Company Name</label>
            <input
              type="text"
              value={profile.companyName}
              onChange={(e) => setProfile({ ...profile, companyName: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Annual Income</label>
            <input
              type="text"
              value={profile.annualIncome}
              onChange={(e) => setProfile({ ...profile, annualIncome: e.target.value })}
              disabled={!isEditing}
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white disabled:opacity-50"
            />
          </div>
        </div>
      </motion.div>

      {/* KYC Documents */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <CreditCard className="w-5 h-5 text-orange-400" />
          KYC Documents
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm text-slate-400 mb-2">PAN Number</label>
            <input
              type="text"
              value={profile.panNumber}
              disabled
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white opacity-50"
            />
          </div>
          <div>
            <label className="block text-sm text-slate-400 mb-2">Aadhar Number</label>
            <input
              type="text"
              value={profile.aadharNumber}
              disabled
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white opacity-50"
            />
          </div>
        </div>
      </motion.div>
    </div>
  )
}
