'use client'

import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  TrendingDown, 
  DollarSign,
  PieChart,
  BarChart3,
  Calendar,
  Download
} from 'lucide-react'

const stats = [
  { label: 'Total Loans Taken', value: '₹38,00,000', change: '+12%', trend: 'up' },
  { label: 'Total Repaid', value: '₹4,56,000', change: '+8%', trend: 'up' },
  { label: 'Outstanding', value: '₹33,44,000', change: '-2%', trend: 'down' },
  { label: 'Interest Paid', value: '₹2,34,000', change: '+5%', trend: 'up' },
]

const monthlyData = [
  { month: 'Jan', emi: 45000, principal: 35000, interest: 10000 },
  { month: 'Feb', emi: 45000, principal: 35200, interest: 9800 },
  { month: 'Mar', emi: 45000, principal: 35400, interest: 9600 },
  { month: 'Apr', emi: 45000, principal: 35600, interest: 9400 },
  { month: 'May', emi: 45000, principal: 35800, interest: 9200 },
  { month: 'Jun', emi: 45000, principal: 36000, interest: 9000 },
]

export default function AnalyticsPage() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">Analytics</h1>
          <p className="text-slate-400">Track your loan performance and insights</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-sm font-medium text-white transition-colors">
          <Download className="w-4 h-4" />
          Export Report
        </button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="glass-card"
          >
            <p className="text-sm text-slate-400 mb-1">{stat.label}</p>
            <p className="text-2xl font-bold text-white mb-2">{stat.value}</p>
            <div className={`flex items-center gap-1 text-sm ${stat.trend === 'up' ? 'text-emerald-400' : 'text-red-400'}`}>
              {stat.trend === 'up' ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
              <span>{stat.change}</span>
              <span className="text-slate-500">vs last month</span>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts Placeholder */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-white flex items-center gap-2">
              <BarChart3 className="w-5 h-5 text-purple-400" />
              EMI Breakdown
            </h3>
            <select className="bg-slate-800/50 border border-slate-700 rounded-lg px-3 py-1 text-sm text-white">
              <option>Last 6 months</option>
              <option>Last year</option>
            </select>
          </div>
          <div className="h-64 flex items-end justify-between gap-2">
            {monthlyData.map((data, index) => (
              <div key={data.month} className="flex-1 flex flex-col items-center gap-2">
                <div className="w-full flex gap-1 h-48">
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: `${(data.principal / 45000) * 100}%` }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                    className="flex-1 bg-emerald-500/60 rounded-t"
                  />
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: `${(data.interest / 45000) * 100}%` }}
                    transition={{ duration: 0.5, delay: index * 0.1 }}
                    className="flex-1 bg-purple-500/60 rounded-t"
                  />
                </div>
                <span className="text-xs text-slate-400">{data.month}</span>
              </div>
            ))}
          </div>
          <div className="flex justify-center gap-6 mt-4">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-emerald-500/60 rounded" />
              <span className="text-sm text-slate-400">Principal</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 bg-purple-500/60 rounded" />
              <span className="text-sm text-slate-400">Interest</span>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass-card"
        >
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-white flex items-center gap-2">
              <PieChart className="w-5 h-5 text-blue-400" />
              Loan Distribution
            </h3>
          </div>
          <div className="h-64 flex items-center justify-center">
            <div className="relative w-48 h-48">
              <svg viewBox="0 0 100 100" className="transform -rotate-90">
                <circle cx="50" cy="50" r="40" fill="none" stroke="#7C3AED" strokeWidth="20" strokeDasharray="50 251" />
                <circle cx="50" cy="50" r="40" fill="none" stroke="#3B82F6" strokeWidth="20" strokeDasharray="80 251" strokeDashoffset="-50" />
                <circle cx="50" cy="50" r="40" fill="none" stroke="#10B981" strokeWidth="20" strokeDasharray="60 251" strokeDashoffset="-130" />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="text-center">
                  <p className="text-3xl font-bold text-white">3</p>
                  <p className="text-sm text-slate-400">Active Loans</p>
                </div>
              </div>
            </div>
          </div>
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-purple-500 rounded" />
                <span className="text-sm text-slate-300">Personal Loan</span>
              </div>
              <span className="text-sm text-white">₹5L (13%)</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-blue-500 rounded" />
                <span className="text-sm text-slate-300">Home Loan</span>
              </div>
              <span className="text-sm text-white">₹25L (66%)</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-emerald-500 rounded" />
                <span className="text-sm text-slate-300">Car Loan</span>
              </div>
              <span className="text-sm text-white">₹8L (21%)</span>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
