'use client'

import { useState } from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import { 
  Plus, 
  Wallet, 
  ArrowRight, 
  Calendar, 
  Percent,
  Clock,
  CheckCircle2,
  AlertCircle,
  MoreVertical
} from 'lucide-react'

// Mock data - replace with API call
const mockLoans = [
  {
    id: 1,
    type: 'Personal Loan - Education',
    amount: 500000,
    interest_rate: 11.5,
    term_months: 24,
    monthly_emi: 23456,
    status: 'active',
    next_due: '2024-02-05',
    progress: 20,
    paid_emis: 5,
    total_emis: 24,
  },
  {
    id: 2,
    type: 'Home Loan',
    amount: 2500000,
    interest_rate: 8.5,
    term_months: 180,
    monthly_emi: 24680,
    status: 'active',
    next_due: '2024-02-10',
    progress: 6,
    paid_emis: 12,
    total_emis: 180,
  },
  {
    id: 3,
    type: 'Car Loan',
    amount: 800000,
    interest_rate: 9.0,
    term_months: 36,
    monthly_emi: 25468,
    status: 'active',
    next_due: '2024-02-15',
    progress: 22,
    paid_emis: 8,
    total_emis: 36,
  },
]

const statusColors: Record<string, string> = {
  active: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
  pending: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  approved: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
  rejected: 'bg-red-500/20 text-red-400 border-red-500/30',
  closed: 'bg-slate-500/20 text-slate-400 border-slate-500/30',
}

function LoanCard({ loan }: { loan: typeof mockLoans[0] }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card group"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500/20 to-blue-500/20 flex items-center justify-center">
            <Wallet className="w-6 h-6 text-purple-400" />
          </div>
          <div>
            <h3 className="font-semibold text-white">{loan.type}</h3>
            <p className="text-sm text-slate-400">Loan #{loan.id}</p>
          </div>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium border ${statusColors[loan.status]}`}>
          {loan.status.charAt(0).toUpperCase() + loan.status.slice(1)}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-sm text-slate-400 mb-1">Loan Amount</p>
          <p className="text-xl font-bold text-white">₹{loan.amount.toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-slate-400 mb-1">Monthly EMI</p>
          <p className="text-xl font-bold text-white">₹{loan.monthly_emi.toLocaleString()}</p>
        </div>
        <div>
          <p className="text-sm text-slate-400 mb-1">Interest Rate</p>
          <p className="text-lg font-semibold text-white">{loan.interest_rate}%</p>
        </div>
        <div>
          <p className="text-sm text-slate-400 mb-1">Next Due</p>
          <p className="text-lg font-semibold text-white">{loan.next_due}</p>
        </div>
      </div>

      {/* Progress */}
      <div className="mb-4">
        <div className="flex justify-between text-sm mb-2">
          <span className="text-slate-400">Repayment Progress</span>
          <span className="text-white">{loan.paid_emis}/{loan.total_emis} EMIs</span>
        </div>
        <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${loan.progress}%` }}
            transition={{ duration: 1, delay: 0.2 }}
            className="h-full bg-gradient-to-r from-purple-500 to-blue-500 rounded-full"
          />
        </div>
      </div>

      {/* Actions */}
      <div className="flex gap-3">
        <Link 
          href={`/dashboard/loans/${loan.id}`}
          className="flex-1 py-2 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-center text-sm font-medium text-white transition-colors"
        >
          View Details
        </Link>
        <Link 
          href={`/dashboard/emis?loan=${loan.id}`}
          className="flex-1 py-2 bg-gradient-to-r from-purple-600/80 to-blue-600/80 hover:from-purple-600 hover:to-blue-600 rounded-xl text-center text-sm font-medium text-white transition-all"
        >
          Pay EMI
        </Link>
      </div>
    </motion.div>
  )
}

export default function LoansPage() {
  const [filter, setFilter] = useState('all')

  const stats = [
    { label: 'Active Loans', value: '3', icon: Wallet, color: 'purple' },
    { label: 'Total Borrowed', value: '₹38L', icon: Wallet, color: 'blue' },
    { label: 'Next EMI', value: '₹45,000', icon: Calendar, color: 'orange' },
    { label: 'Avg Interest', value: '9.7%', icon: Percent, color: 'green' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">My Loans</h1>
          <p className="text-slate-400">Manage your loans and track repayments</p>
        </div>
        <Link 
          href="/dashboard/loans/apply"
          className="glass-button flex items-center gap-2"
        >
          <Plus className="w-5 h-5" />
          Apply for Loan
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
              className="glass-card p-4"
            >
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-xl bg-${stat.color}-500/20 flex items-center justify-center`}>
                  <Icon className={`w-5 h-5 text-${stat.color}-400`} />
                </div>
                <div>
                  <p className="text-sm text-slate-400">{stat.label}</p>
                  <p className="text-xl font-bold text-white">{stat.value}</p>
                </div>
              </div>
            </motion.div>
          )
        })}
      </div>

      {/* Filters */}
      <div className="flex gap-2">
        {['all', 'active', 'closed'].map((f) => (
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

      {/* Loans Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {mockLoans.map((loan) => (
          <LoanCard key={loan.id} loan={loan} />
        ))}
      </div>

      {/* Empty State */}
      {mockLoans.length === 0 && (
        <div className="text-center py-16">
          <div className="w-20 h-20 bg-slate-800/50 rounded-full flex items-center justify-center mx-auto mb-4">
            <Wallet className="w-10 h-10 text-slate-500" />
          </div>
          <h3 className="text-xl font-semibold text-white mb-2">No loans found</h3>
          <p className="text-slate-400 mb-6">You haven&apos;t applied for any loans yet</p>
          <Link href="/dashboard/loans/apply" className="glass-button">
            Apply for Your First Loan
          </Link>
        </div>
      )}
    </div>
  )
}
