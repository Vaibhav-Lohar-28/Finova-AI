'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { 
  CreditCard, 
  Calendar, 
  AlertCircle, 
  CheckCircle2,
  Clock,
  ArrowRight,
  Wallet,
  TrendingUp,
  AlertTriangle
} from 'lucide-react'

// Mock data
const mockEMIs = [
  {
    id: 1,
    loan_type: 'Personal Loan - Education',
    emi_number: 5,
    total_emis: 24,
    amount: 23456,
    due_date: '2024-02-05',
    status: 'upcoming',
    days_left: 5,
  },
  {
    id: 2,
    loan_type: 'Home Loan',
    emi_number: 12,
    total_emis: 180,
    amount: 24680,
    due_date: '2024-02-10',
    status: 'upcoming',
    days_left: 10,
  },
  {
    id: 3,
    loan_type: 'Car Loan',
    emi_number: 8,
    total_emis: 36,
    amount: 25468,
    due_date: '2024-01-28',
    status: 'overdue',
    days_left: -5,
    penalty: 500,
  },
  {
    id: 4,
    loan_type: 'Personal Loan - Education',
    emi_number: 4,
    total_emis: 24,
    amount: 23456,
    due_date: '2024-01-05',
    status: 'paid',
    paid_date: '2024-01-05',
  },
]

const stats = [
  { label: 'Next EMI Due', value: '₹23,456', date: 'Feb 5, 2024', icon: Calendar, color: 'purple', urgent: true },
  { label: 'Total Pending', value: '₹73,604', count: '3 EMIs', icon: Wallet, color: 'blue' },
  { label: 'Overdue Amount', value: '₹25,968', penalty: '+₹500 penalty', icon: AlertTriangle, color: 'red', urgent: true },
  { label: 'Paid This Year', value: '₹93,824', count: '4 EMIs', icon: CheckCircle2, color: 'emerald' },
]

function EMICard({ emi }: { emi: typeof mockEMIs[0] }) {
  const statusConfig = {
    upcoming: { 
      color: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
      icon: Calendar,
      label: 'Upcoming'
    },
    overdue: { 
      color: 'bg-red-500/20 text-red-400 border-red-500/30',
      icon: AlertCircle,
      label: 'Overdue'
    },
    paid: { 
      color: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
      icon: CheckCircle2,
      label: 'Paid'
    },
  }

  const config = statusConfig[emi.status as keyof typeof statusConfig]
  const StatusIcon = config.icon

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card group"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className={`w-12 h-12 rounded-xl ${config.color.split(' ')[0]} flex items-center justify-center`}>
            <StatusIcon className={`w-6 h-6 ${config.color.split(' ')[1]}`} />
          </div>
          <div>
            <h3 className="font-semibold text-white">{emi.loan_type}</h3>
            <p className="text-sm text-slate-400">EMI {emi.emi_number} of {emi.total_emis}</p>
          </div>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium border ${config.color}`}>
          {config.label}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-sm text-slate-400 mb-1">EMI Amount</p>
          <p className="text-2xl font-bold text-white">₹{emi.amount.toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-slate-400 mb-1">Due Date</p>
          <p className="text-lg font-semibold text-white">{emi.due_date}</p>
          {emi.status === 'upcoming' && (
            <p className={`text-sm ${emi.days_left <= 3 ? 'text-red-400' : 'text-slate-400'}`}>
              {emi.days_left} days left
            </p>
          )}
          {emi.status === 'overdue' && (
            <p className="text-sm text-red-400">
              {Math.abs(emi.days_left)} days overdue
            </p>
          )}
        </div>
      </div>

      {emi.penalty && (
        <div className="flex items-center gap-2 p-3 bg-red-500/10 border border-red-500/20 rounded-xl mb-4">
          <AlertTriangle className="w-5 h-5 text-red-400" />
          <p className="text-sm text-red-400">
            Penalty: ₹{emi.penalty} applied
          </p>
        </div>
      )}

      {emi.status !== 'paid' && (
        <button className="w-full py-3 bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-500 hover:to-blue-500 rounded-xl text-white font-semibold transition-all flex items-center justify-center gap-2">
          <CreditCard className="w-5 h-5" />
          Pay Now
        </button>
      )}

      {emi.status === 'paid' && emi.paid_date && (
        <div className="flex items-center gap-2 text-emerald-400">
          <CheckCircle2 className="w-5 h-5" />
          <span className="font-medium">Paid on {emi.paid_date}</span>
        </div>
      )}
    </motion.div>
  )
}

export default function EMIsPage() {
  const [filter, setFilter] = useState('all')

  const filteredEMIs = mockEMIs.filter(emi => {
    if (filter === 'all') return true
    return emi.status === filter
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">EMI Payments</h1>
          <p className="text-slate-400">Manage and track your EMI payments</p>
        </div>
        <Link 
          href="/dashboard/emis/autopay"
          className="px-4 py-2 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-sm font-medium text-white transition-colors"
        >
          Setup AutoPay
        </Link>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className={`glass-card p-4 ${stat.urgent ? 'ring-1 ring-red-500/30' : ''}`}
            >
              <div className="flex items-start justify-between">
                <div className={`w-10 h-10 rounded-xl bg-${stat.color}-500/20 flex items-center justify-center`}>
                  <Icon className={`w-5 h-5 text-${stat.color}-400`} />
                </div>
                {stat.urgent && (
                  <span className="px-2 py-1 bg-red-500/20 text-red-400 text-xs rounded-full">
                    Action Required
                  </span>
                )}
              </div>
              <div className="mt-3">
                <p className="text-sm text-slate-400">{stat.label}</p>
                <p className="text-2xl font-bold text-white">{stat.value}</p>
                {stat.date && <p className="text-sm text-slate-500">{stat.date}</p>}
                {stat.count && <p className="text-sm text-slate-500">{stat.count}</p>}
                {stat.penalty && <p className="text-sm text-red-400">{stat.penalty}</p>}
              </div>
            </motion.div>
          )
        })}
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-2">
        {['all', 'upcoming', 'overdue', 'paid'].map((f) => (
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

      {/* EMIs Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {filteredEMIs.map((emi) => (
          <EMICard key={emi.id} emi={emi} />
        ))}
      </div>

      {/* Quick Actions */}
      <div className="glass-card">
        <h3 className="text-lg font-semibold text-white mb-4">Payment Options</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <button className="p-4 bg-slate-800/50 hover:bg-slate-800 rounded-xl transition-colors text-left">
            <CreditCard className="w-8 h-8 text-purple-400 mb-3" />
            <p className="font-medium text-white">Pay via UPI</p>
            <p className="text-sm text-slate-400">Instant payment</p>
          </button>
          <button className="p-4 bg-slate-800/50 hover:bg-slate-800 rounded-xl transition-colors text-left">
            <Wallet className="w-8 h-8 text-blue-400 mb-3" />
            <p className="font-medium text-white">Net Banking</p>
            <p className="text-sm text-slate-400">Any bank account</p>
          </button>
          <button className="p-4 bg-slate-800/50 hover:bg-slate-800 rounded-xl transition-colors text-left">
            <TrendingUp className="w-8 h-8 text-emerald-400 mb-3" />
            <p className="font-medium text-white">AutoPay</p>
            <p className="text-sm text-slate-400">Never miss a payment</p>
          </button>
        </div>
      </div>
    </div>
  )
}
