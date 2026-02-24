'use client'

import { motion } from 'framer-motion'
import { 
  Wallet, 
  TrendingUp, 
  CreditCard, 
  AlertCircle,
  ArrowUpRight,
  ArrowDownRight,
  Calendar,
  CheckCircle2,
  Clock
} from 'lucide-react'
import Link from 'next/link'

// Animated Counter Component
function AnimatedCounter({ value, prefix = '', suffix = '', decimals = 0 }: { 
  value: number
  prefix?: string
  suffix?: string
  decimals?: number
}) {
  return (
    <motion.span
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      className="tabular-nums"
    >
      {prefix}{value.toFixed(decimals)}{suffix}
    </motion.span>
  )
}

// 3D Tilt Card Component
function TiltCard({ children, className = '' }: { children: React.ReactNode, className?: string }) {
  return (
    <motion.div
      className={`glass-card ${className}`}
      whileHover={{ 
        scale: 1.02,
        rotateX: 5,
        rotateY: 5,
        z: 50
      }}
      transition={{ type: 'spring', stiffness: 300, damping: 20 }}
      style={{ perspective: 1000, transformStyle: 'preserve-3d' }}
    >
      {children}
    </motion.div>
  )
}

// Stat Card Component
function StatCard({ 
  title, 
  value, 
  prefix = '',
  suffix = '',
  decimals = 0,
  change, 
  changeType,
  icon: Icon,
  color 
}: { 
  title: string
  value: number
  prefix?: string
  suffix?: string
  decimals?: number
  change: number
  changeType: 'positive' | 'negative'
  icon: any
  color: string
}) {
  const colorClasses = {
    purple: 'from-purple-500 to-purple-600',
    blue: 'from-blue-500 to-blue-600',
    green: 'from-emerald-500 to-emerald-600',
    orange: 'from-orange-500 to-orange-600',
    red: 'from-red-500 to-red-600'
  }

  return (
    <TiltCard>
      <div className="flex items-start justify-between mb-4">
        <div className={`p-3 rounded-xl bg-gradient-to-br ${colorClasses[color as keyof typeof colorClasses]} shadow-lg`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
        <div className={`flex items-center gap-1 text-sm font-medium ${changeType === 'positive' ? 'text-emerald-400' : 'text-red-400'}`}>
          {changeType === 'positive' ? <ArrowUpRight className="w-4 h-4" /> : <ArrowDownRight className="w-4 h-4" />}
          {change}%
        </div>
      </div>
      <h3 className="text-slate-400 text-sm font-medium mb-1">{title}</h3>
      <p className="text-3xl font-bold text-white">
        <AnimatedCounter value={value} prefix={prefix} suffix={suffix} decimals={decimals} />
      </p>
    </TiltCard>
  )
}

// Progress Ring Component
function ProgressRing({ 
  progress, 
  size = 120, 
  strokeWidth = 8, 
  color = '#7C3AED',
  children 
}: { 
  progress: number
  size?: number
  strokeWidth?: number
  color?: string
  children?: React.ReactNode
}) {
  const radius = (size - strokeWidth) / 2
  const circumference = radius * 2 * Math.PI
  const offset = circumference - (progress / 100) * circumference

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg className="transform -rotate-90" width={size} height={size}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255,255,255,0.1)"
          strokeWidth={strokeWidth}
          fill="none"
        />
        <motion.circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth={strokeWidth}
          fill="none"
          strokeLinecap="round"
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.5, ease: 'easeOut' }}
          style={{ strokeDasharray: circumference }}
        />
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">
        {children}
      </div>
    </div>
  )
}

// Activity Item Component
function ActivityItem({ 
  title, 
  description, 
  time, 
  type,
  icon: Icon 
}: { 
  title: string
  description: string
  time: string
  type: 'success' | 'warning' | 'info'
  icon: any
}) {
  const typeColors = {
    success: 'bg-emerald-500/20 text-emerald-400',
    warning: 'bg-orange-500/20 text-orange-400',
    info: 'bg-blue-500/20 text-blue-400'
  }

  return (
    <motion.div 
      className="flex items-start gap-4 p-4 rounded-xl hover:bg-white/5 transition-colors cursor-pointer"
      whileHover={{ x: 4 }}
    >
      <div className={`p-2 rounded-lg ${typeColors[type]}`}>
        <Icon className="w-5 h-5" />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-white font-medium truncate">{title}</p>
        <p className="text-slate-400 text-sm truncate">{description}</p>
      </div>
      <span className="text-slate-500 text-xs whitespace-nowrap">{time}</span>
    </motion.div>
  )
}

// Main Dashboard Page
export default function DashboardPage() {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  }

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0 }
  }

  return (
    <motion.div 
      className="space-y-6"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {/* Welcome Section */}
      <motion.div variants={itemVariants} className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white mb-1">Welcome back, Vaibhav! 👋</h2>
          <p className="text-slate-400">Here's what's happening with your loans today.</p>
        </div>
        <Link 
          href="/dashboard/loans/apply"
          className="glass-button"
        >
          Apply for Loan
        </Link>
      </motion.div>

      {/* Stats Grid */}
      <motion.div variants={itemVariants} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Active Loans"
          value={3}
          change={12}
          changeType="positive"
          icon={Wallet}
          color="purple"
        />
        <StatCard
          title="Total Outstanding"
          value={1250000}
          prefix="₹"
          change={8}
          changeType="negative"
          icon={CreditCard}
          color="blue"
        />
        <StatCard
          title="Credit Score"
          value={742}
          change={15}
          changeType="positive"
          icon={TrendingUp}
          color="green"
        />
        <StatCard
          title="Next EMI Due"
          value={45000}
          prefix="₹"
          change={0}
          changeType="positive"
          icon={Calendar}
          color="orange"
        />
      </motion.div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Credit Score Card */}
        <motion.div variants={itemVariants}>
          <TiltCard className="h-full">
            <h3 className="text-lg font-semibold text-white mb-6">Credit Health</h3>
            <div className="flex flex-col items-center">
              <ProgressRing progress={86} color="#10B981">
                <div className="text-center">
                  <span className="text-4xl font-bold text-white">742</span>
                  <p className="text-emerald-400 text-sm font-medium">Good</p>
                </div>
              </ProgressRing>
              <div className="mt-6 grid grid-cols-2 gap-4 w-full">
                <div className="text-center p-3 rounded-lg bg-white/5">
                  <p className="text-2xl font-bold text-white">₹10L</p>
                  <p className="text-slate-400 text-xs">Eligible Amount</p>
                </div>
                <div className="text-center p-3 rounded-lg bg-white/5">
                  <p className="text-2xl font-bold text-white">10.5%</p>
                  <p className="text-slate-400 text-xs">Best Rate</p>
                </div>
              </div>
            </div>
          </TiltCard>
        </motion.div>

        {/* Upcoming EMIs */}
        <motion.div variants={itemVariants} className="lg:col-span-2">
          <TiltCard className="h-full">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white">Upcoming EMIs</h3>
              <Link href="/dashboard/emis" className="text-purple-400 text-sm hover:text-purple-300 transition-colors">
                View All →
              </Link>
            </div>
            <div className="space-y-4">
              {[
                { 
                  loan: 'Personal Loan - Education', 
                  emiNumber: '5/24',
                  amount: 45000, 
                  dueDate: '2024-02-05',
                  daysLeft: 5,
                  status: 'upcoming'
                },
                { 
                  loan: 'Home Loan', 
                  emiNumber: '12/180',
                  amount: 52000, 
                  dueDate: '2024-02-10',
                  daysLeft: 10,
                  status: 'upcoming'
                },
                { 
                  loan: 'Car Loan', 
                  emiNumber: '8/36',
                  amount: 28000, 
                  dueDate: '2024-02-15',
                  daysLeft: 15,
                  status: 'upcoming'
                },
              ].map((emi, index) => (
                <motion.div 
                  key={index}
                  className="flex items-center justify-between p-4 rounded-xl bg-white/5 hover:bg-white/10 transition-colors"
                  whileHover={{ scale: 1.01 }}
                >
                  <div className="flex items-center gap-4">
                    <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                      emi.daysLeft <= 5 ? 'bg-orange-500/20 text-orange-400' : 'bg-blue-500/20 text-blue-400'
                    }`}>
                      <Calendar className="w-6 h-6" />
                    </div>
                    <div>
                      <p className="text-white font-medium">{emi.loan}</p>
                      <p className="text-slate-400 text-sm">EMI {emi.emiNumber} • Due {emi.dueDate}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-white font-bold">₹{emi.amount.toLocaleString()}</p>
                    <p className={`text-sm ${emi.daysLeft <= 5 ? 'text-orange-400' : 'text-slate-400'}`}>
                      {emi.daysLeft} days left
                    </p>
                  </div>
                </motion.div>
              ))}
            </div>
          </TiltCard>
        </motion.div>
      </div>

      {/* Bottom Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Activity */}
        <motion.div variants={itemVariants}>
          <TiltCard className="h-full">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white">Recent Activity</h3>
              <Link href="/dashboard/activity" className="text-purple-400 text-sm hover:text-purple-300 transition-colors">
                View All →
              </Link>
            </div>
            <div className="space-y-2">
              <ActivityItem
                title="EMI Payment Received"
                description="Personal Loan EMI #4 paid successfully"
                time="2 hours ago"
                type="success"
                icon={CheckCircle2}
              />
              <ActivityItem
                title="Loan Application Submitted"
                description="Home loan application under review"
                time="1 day ago"
                type="info"
                icon={Clock}
              />
              <ActivityItem
                title="Credit Score Updated"
                description="Your credit score increased by 15 points"
                time="2 days ago"
                type="success"
                icon={TrendingUp}
              />
              <ActivityItem
                title="Payment Reminder"
                description="Upcoming EMI due in 5 days"
                time="3 days ago"
                type="warning"
                icon={AlertCircle}
              />
            </div>
          </TiltCard>
        </motion.div>

        {/* Quick Actions */}
        <motion.div variants={itemVariants}>
          <TiltCard className="h-full">
            <h3 className="text-lg font-semibold text-white mb-6">Quick Actions</h3>
            <div className="grid grid-cols-2 gap-4">
              {[
                { label: 'Pay EMI', icon: CreditCard, href: '/dashboard/emis', color: 'bg-purple-500/20 text-purple-400' },
                { label: 'Apply Loan', icon: Wallet, href: '/dashboard/loans/apply', color: 'bg-blue-500/20 text-blue-400' },
                { label: 'Check Credit', icon: TrendingUp, href: '/dashboard/credit-score', color: 'bg-emerald-500/20 text-emerald-400' },
                { label: 'View Statements', icon: Calendar, href: '/dashboard/statements', color: 'bg-orange-500/20 text-orange-400' },
              ].map((action, index) => {
                const Icon = action.icon
                return (
                  <Link key={index} href={action.href}>
                    <motion.div 
                      className="p-4 rounded-xl bg-white/5 hover:bg-white/10 transition-colors text-center"
                      whileHover={{ scale: 1.05, y: -2 }}
                      whileTap={{ scale: 0.98 }}
                    >
                      <div className={`w-12 h-12 rounded-xl ${action.color} flex items-center justify-center mx-auto mb-3`}>
                        <Icon className="w-6 h-6" />
                      </div>
                      <p className="text-white font-medium text-sm">{action.label}</p>
                    </motion.div>
                  </Link>
                )
              })}
            </div>
          </TiltCard>
        </motion.div>
      </div>
    </motion.div>
  )
}
