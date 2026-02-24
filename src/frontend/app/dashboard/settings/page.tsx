'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  Bell, 
  Lock, 
  Shield, 
  Moon, 
  Globe,
  Smartphone,
  Mail,
  Save,
  CheckCircle2
} from 'lucide-react'

export default function SettingsPage() {
  const [settings, setSettings] = useState({
    emailNotifications: true,
    smsNotifications: true,
    pushNotifications: true,
    marketingEmails: false,
    twoFactorAuth: true,
    biometricLogin: false,
    darkMode: true,
    language: 'en',
  })

  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  const Toggle = ({ checked, onChange }: { checked: boolean; onChange: (checked: boolean) => void }) => (
    <button
      onClick={() => onChange(!checked)}
      className={`relative w-12 h-6 rounded-full transition-colors ${
        checked ? 'bg-purple-500' : 'bg-slate-700'
      }`}
    >
      <motion.div
        animate={{ x: checked ? 24 : 2 }}
        className="absolute top-1 w-4 h-4 bg-white rounded-full"
      />
    </button>
  )

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">Settings</h1>
          <p className="text-slate-400">Manage your preferences and security</p>
        </div>
        <button
          onClick={handleSave}
          className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-xl text-sm font-medium text-white hover:opacity-90 transition-opacity"
        >
          {saved ? <CheckCircle2 className="w-4 h-4" /> : <Save className="w-4 h-4" />}
          {saved ? 'Saved!' : 'Save Changes'}
        </button>
      </div>

      {/* Notifications */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Bell className="w-5 h-5 text-purple-400" />
          Notifications
        </h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Email Notifications</p>
              <p className="text-sm text-slate-400">Receive updates via email</p>
            </div>
            <Toggle 
              checked={settings.emailNotifications} 
              onChange={(checked) => setSettings({ ...settings, emailNotifications: checked })} 
            />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">SMS Notifications</p>
              <p className="text-sm text-slate-400">Receive updates via SMS</p>
            </div>
            <Toggle 
              checked={settings.smsNotifications} 
              onChange={(checked) => setSettings({ ...settings, smsNotifications: checked })} 
            />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Push Notifications</p>
              <p className="text-sm text-slate-400">Receive push notifications</p>
            </div>
            <Toggle 
              checked={settings.pushNotifications} 
              onChange={(checked) => setSettings({ ...settings, pushNotifications: checked })} 
            />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Marketing Emails</p>
              <p className="text-sm text-slate-400">Receive promotional offers</p>
            </div>
            <Toggle 
              checked={settings.marketingEmails} 
              onChange={(checked) => setSettings({ ...settings, marketingEmails: checked })} 
            />
          </div>
        </div>
      </motion.div>

      {/* Security */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Shield className="w-5 h-5 text-emerald-400" />
          Security
        </h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Two-Factor Authentication</p>
              <p className="text-sm text-slate-400">Add an extra layer of security</p>
            </div>
            <Toggle 
              checked={settings.twoFactorAuth} 
              onChange={(checked) => setSettings({ ...settings, twoFactorAuth: checked })} 
            />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Biometric Login</p>
              <p className="text-sm text-slate-400">Use fingerprint or face recognition</p>
            </div>
            <Toggle 
              checked={settings.biometricLogin} 
              onChange={(checked) => setSettings({ ...settings, biometricLogin: checked })} 
            />
          </div>
          <div className="pt-4 border-t border-slate-800">
            <button className="w-full py-3 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-white font-medium transition-colors">
              Change Password
            </button>
          </div>
        </div>
      </motion.div>

      {/* Appearance */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Moon className="w-5 h-5 text-blue-400" />
          Appearance
        </h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Dark Mode</p>
              <p className="text-sm text-slate-400">Use dark theme</p>
            </div>
            <Toggle 
              checked={settings.darkMode} 
              onChange={(checked) => setSettings({ ...settings, darkMode: checked })} 
            />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Language</p>
              <p className="text-sm text-slate-400">Select your preferred language</p>
            </div>
            <select 
              value={settings.language}
              onChange={(e) => setSettings({ ...settings, language: e.target.value })}
              className="bg-slate-800/50 border border-slate-700 rounded-xl py-2 px-4 text-white"
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
            </select>
          </div>
        </div>
      </motion.div>

      {/* Danger Zone */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="glass-card border-red-500/20"
      >
        <h3 className="text-lg font-semibold text-red-400 mb-4">Danger Zone</h3>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-white">Delete Account</p>
              <p className="text-sm text-slate-400">Permanently delete your account and data</p>
            </div>
            <button className="px-4 py-2 bg-red-500/20 text-red-400 rounded-xl hover:bg-red-500/30 transition-colors">
              Delete
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
