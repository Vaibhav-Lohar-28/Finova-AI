'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  Bell, 
  CheckCircle2, 
  AlertCircle, 
  Clock,
  CreditCard,
  TrendingUp,
  Trash2,
  CheckCheck
} from 'lucide-react'

const mockNotifications = [
  {
    id: 1,
    type: 'payment',
    title: 'EMI Payment Successful',
    message: 'Your EMI of ₹23,456 for Personal Loan has been received.',
    time: '2 hours ago',
    read: false,
    icon: CheckCircle2,
    color: 'emerald',
  },
  {
    id: 2,
    type: 'alert',
    title: 'Upcoming EMI Due',
    message: 'Your EMI of ₹23,456 is due in 3 days. Ensure sufficient balance.',
    time: '1 day ago',
    read: false,
    icon: AlertCircle,
    color: 'orange',
  },
  {
    id: 3,
    type: 'update',
    title: 'Credit Score Updated',
    message: 'Your credit score increased by 15 points to 742.',
    time: '2 days ago',
    read: true,
    icon: TrendingUp,
    color: 'blue',
  },
  {
    id: 4,
    type: 'payment',
    title: 'Auto-Debit Enabled',
    message: 'Auto-debit has been successfully set up for your Home Loan.',
    time: '3 days ago',
    read: true,
    icon: CreditCard,
    color: 'purple',
  },
  {
    id: 5,
    type: 'alert',
    title: 'Profile Verification Pending',
    message: 'Please complete your KYC verification to apply for new loans.',
    time: '5 days ago',
    read: true,
    icon: Clock,
    color: 'yellow',
  },
]

export default function NotificationsPage() {
  const [notifications, setNotifications] = useState(mockNotifications)
  const [filter, setFilter] = useState('all')

  const unreadCount = notifications.filter(n => !n.read).length

  const markAllAsRead = () => {
    setNotifications(notifications.map(n => ({ ...n, read: true })))
  }

  const clearAll = () => {
    setNotifications([])
  }

  const filteredNotifications = notifications.filter(n => {
    if (filter === 'all') return true
    if (filter === 'unread') return !n.read
    return n.type === filter
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-bold text-white">Notifications</h1>
          {unreadCount > 0 && (
            <span className="px-3 py-1 bg-purple-500/20 text-purple-400 rounded-full text-sm font-medium">
              {unreadCount} new
            </span>
          )}
        </div>
        <div className="flex gap-2">
          <button
            onClick={markAllAsRead}
            className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-sm font-medium text-white transition-colors"
          >
            <CheckCheck className="w-4 h-4" />
            Mark all read
          </button>
          <button
            onClick={clearAll}
            className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 hover:bg-red-500/20 hover:text-red-400 rounded-xl text-sm font-medium text-white transition-colors"
          >
            <Trash2 className="w-4 h-4" />
            Clear all
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-2">
        {['all', 'unread', 'payment', 'alert', 'update'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
              filter === f
                ? 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/50'
            }`}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {/* Notifications List */}
      <div className="space-y-4">
        {filteredNotifications.map((notification, index) => {
          const Icon = notification.icon
          return (
            <motion.div
              key={notification.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.05 }}
              className={`glass-card flex items-start gap-4 ${!notification.read ? 'bg-purple-500/5 border-purple-500/20' : ''}`}
            >
              <div className={`w-12 h-12 rounded-xl bg-${notification.color}-500/20 flex items-center justify-center flex-shrink-0`}>
                <Icon className={`w-6 h-6 text-${notification.color}-400`} />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <h3 className="font-semibold text-white flex items-center gap-2">
                      {notification.title}
                      {!notification.read && (
                        <span className="w-2 h-2 bg-purple-500 rounded-full" />
                      )}
                    </h3>
                    <p className="text-slate-400 mt-1">{notification.message}</p>
                    <p className="text-sm text-slate-500 mt-2">{notification.time}</p>
                  </div>
                </div>
              </div>
            </motion.div>
          )
        })}
      </div>

      {filteredNotifications.length === 0 && (
        <div className="text-center py-16">
          <div className="w-20 h-20 bg-slate-800/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <Bell className="w-10 h-10 text-slate-500" />
          </div>
          <h3 className="text-xl font-semibold text-white mb-2">No notifications</h3>
          <p className="text-slate-400">You&apos;re all caught up!</p>
        </div>
      )}
    </div>
  )
}
