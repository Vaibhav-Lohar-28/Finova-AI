'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  TrendingDown, 
  AlertCircle,
  CheckCircle2,
  Clock,
  CreditCard,
  Building2,
  FileText,
  Sparkles,
  ArrowRight,
  RefreshCw
} from 'lucide-react'

// Mock credit score data
const creditData = {
  score: 742,
  previousScore: 727,
  rating: 'Good',
  range: '700-749',
  defaultProbability: 0.08,
  riskCategory: 'low',
  lastUpdated: '2024-01-15',
  nextUpdate: '2024-02-15',
}

const factors = [
  { 
    name: 'Payment History', 
    weight: 35, 
    score: 280, 
    maxScore: 297.5, 
    rating: 'excellent',
    icon: Clock,
    details: '98% on-time payments',
    trend: 'up'
  },
  { 
    name: 'Credit Utilization', 
    weight: 30, 
    score: 230, 
    maxScore: 255, 
    rating: 'good',
    icon: CreditCard,
    details: '25% utilization',
    trend: 'stable'
  },
  { 
    name: 'Credit History', 
    weight: 15, 
    score: 110, 
    maxScore: 127.5, 
    rating: 'good',
    icon: Building2,
    details: '4 years avg. age',
    trend: 'up'
  },
  { 
    name: 'Credit Mix', 
    weight: 10, 
    score: 75, 
    maxScore: 85, 
    rating: 'good',
    icon: FileText,
    details: '3 account types',
    trend: 'stable'
  },
  { 
    name: 'New Credit', 
    weight: 10, 
    score: 70, 
    maxScore: 85, 
    rating: 'fair',
    icon: Sparkles,
    details: '2 recent inquiries',
    trend: 'down'
  },
]

const recommendations = [
  'Eligible for competitive rates (starting at 10.5%)',
  'Good chances for loan approval',
  'Consider applying for premium credit cards',
  'Maintain current credit behavior',
]

const improvementTips = [
  { title: 'Reduce Credit Utilization', description: 'Keep it below 30% for better score', impact: 'High' },
  { title: 'Avoid New Inquiries', description: 'Wait 6 months before new credit applications', impact: 'Medium' },
  { title: 'Maintain Payment History', description: 'Continue paying bills on time', impact: 'High' },
]

const historyData = [
  { month: 'Aug', score: 710 },
  { month: 'Sep', score: 718 },
  { month: 'Oct', score: 725 },
  { month: 'Nov', score: 727 },
  { month: 'Dec', score: 735 },
  { month: 'Jan', score: 742 },
]

function ProgressRing({ progress, size = 200, strokeWidth = 12, children }: { 
  progress: number
  size?: number
  strokeWidth?: number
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
          stroke="url(#gradient)"
          strokeWidth={strokeWidth}
          fill="none"
          strokeLinecap="round"
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.5, ease: 'easeOut' }}
          style={{ strokeDasharray: circumference }}
        />
        <defs>
          <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#7C3AED" />
            <stop offset="100%" stopColor="#3B82F6" />
          </linearGradient>
        </defs>
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">
        {children}
      </div>
    </div>
  )
}

function FactorCard({ factor }: { factor: typeof factors[0] }) {
  const Icon = factor.icon
  const percentage = (factor.score / factor.maxScore) * 100
  
  const ratingColors = {
    excellent: 'text-emerald-400 bg-emerald-500/20',
    good: 'text-blue-400 bg-blue-500/20',
    fair: 'text-yellow-400 bg-yellow-500/20',
    poor: 'text-red-400 bg-red-500/20',
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-800/50 flex items-center justify-center">
            <Icon className="w-5 h-5 text-purple-400" />
          </div>
          <div>
            <h4 className="font-medium text-white">{factor.name}</h4>
            <p className="text-xs text-slate-400">Weight: {factor.weight}%</p>
          </div>
        </div>
        <span className={`px-2 py-1 rounded-lg text-xs font-medium ${ratingColors[factor.rating as keyof typeof ratingColors]}`}>
          {factor.rating.charAt(0).toUpperCase() + factor.rating.slice(1)}
        </span>
      </div>

      <div className="mb-3">
        <div className="flex justify-between text-sm mb-1">
          <span className="text-slate-400">{factor.details}</span>
          <span className="text-white font-medium">{Math.round(percentage)}%</span>
        </div>
        <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${percentage}%` }}
            transition={{ duration: 1, delay: 0.2 }}
            className="h-full bg-gradient-to-r from-purple-500 to-blue-500 rounded-full"
          />
        </div>
      </div>

      <div className="flex items-center gap-2 text-sm">
        {factor.trend === 'up' && <TrendingUp className="w-4 h-4 text-emerald-400" />}
        {factor.trend === 'down' && <TrendingDown className="w-4 h-4 text-red-400" />}
        {factor.trend === 'stable' && <div className="w-4 h-4 rounded-full bg-slate-500" />}
        <span className={
          factor.trend === 'up' ? 'text-emerald-400' : 
          factor.trend === 'down' ? 'text-red-400' : 'text-slate-400'
        }>
          {factor.trend.charAt(0).toUpperCase() + factor.trend.slice(1)}
        </span>
      </div>
    </motion.div>
  )
}

export default function CreditScorePage() {
  const [isRefreshing, setIsRefreshing] = useState(false)

  const handleRefresh = async () => {
    setIsRefreshing(true)
    await new Promise(resolve => setTimeout(resolve, 2000))
    setIsRefreshing(false)
  }

  const scoreProgress = ((creditData.score - 300) / (850 - 300)) * 100

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white mb-1">Credit Score</h1>
          <p className="text-slate-400">Monitor and improve your credit health</p>
        </div>
        <button
          onClick={handleRefresh}
          disabled={isRefreshing}
          className="flex items-center gap-2 px-4 py-2 bg-slate-800/50 hover:bg-slate-800 rounded-xl text-sm font-medium text-white transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
          Refresh Score
        </button>
      </div>

      {/* Main Score Card */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-card"
        >
          <div className="flex items-center justify-center py-8">
            <ProgressRing progress={scoreProgress} size={240} strokeWidth={16}>
              <div className="text-center">
                <motion.span
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="text-6xl font-bold text-white block"
                >
                  {creditData.score}
                </motion.span>
                <span className="text-emerald-400 font-medium">{creditData.rating}</span>
                <p className="text-sm text-slate-400 mt-2">Range: {creditData.range}</p>
              </div>
            </ProgressRing>
          </div>

          <div className="grid grid-cols-3 gap-4 pt-6 border-t border-slate-800">
            <div className="text-center">
              <p className="text-sm text-slate-400 mb-1">Change</p>
              <p className="text-lg font-semibold text-emerald-400 flex items-center justify-center gap-1">
                <TrendingUp className="w-4 h-4" />
                +{creditData.score - creditData.previousScore}
              </p>
            </div>
            <div className="text-center">
              <p className="text-sm text-slate-400 mb-1">Risk Level</p>
              <p className="text-lg font-semibold text-emerald-400 capitalize">
                {creditData.riskCategory}
              </p>
            </div>
            <div className="text-center">
              <p className="text-sm text-slate-400 mb-1">Default Prob.</p>
              <p className="text-lg font-semibold text-white">
                {(creditData.defaultProbability * 100).toFixed(1)}%
              </p>
            </div>
          </div>
        </motion.div>

        {/* Recommendations */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card"
        >
          <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-purple-400" />
            Recommendations
          </h3>
          <div className="space-y-3">
            {recommendations.map((rec, index) => (
              <div key={index} className="flex items-start gap-3">
                <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                <p className="text-slate-300 text-sm">{rec}</p>
              </div>
            ))}
          </div>

          <div className="mt-6 pt-6 border-t border-slate-800">
            <h4 className="font-medium text-white mb-3">Improvement Tips</h4>
            <div className="space-y-3">
              {improvementTips.map((tip, index) => (
                <div key={index} className="flex items-start justify-between p-3 bg-slate-800/30 rounded-xl">
                  <div>
                    <p className="font-medium text-white text-sm">{tip.title}</p>
                    <p className="text-xs text-slate-400">{tip.description}</p>
                  </div>
                  <span className={`px-2 py-1 rounded-lg text-xs font-medium ${
                    tip.impact === 'High' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-yellow-500/20 text-yellow-400'
                  }`}>
                    {tip.impact} Impact
                  </span>
                </div>
              ))}
            </div>
          </div>
        </motion.div>
      </div>

      {/* Credit Factors */}
      <div>
        <h3 className="text-lg font-semibold text-white mb-4">Credit Factors</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {factors.map((factor) => (
            <FactorCard key={factor.name} factor={factor} />
          ))}
        </div>
      </div>

      {/* Score History */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="glass-card"
      >
        <h3 className="text-lg font-semibold text-white mb-4">Score History</h3>
        <div className="flex items-end justify-between h-40 px-4">
          {historyData.map((data, index) => (
            <div key={data.month} className="flex flex-col items-center gap-2 flex-1">
              <motion.div
                initial={{ height: 0 }}
                animate={{ height: `${(data.score - 700) * 2}px` }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                className="w-12 bg-gradient-to-t from-purple-500/50 to-blue-500/50 rounded-t-lg relative group"
              >
                <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-slate-800 px-2 py-1 rounded-lg text-xs text-white opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                  {data.score}
                </div>
              </motion.div>
              <span className="text-sm text-slate-400">{data.month}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Footer Info */}
      <div className="flex items-center justify-between text-sm text-slate-500">
        <p>Last updated: {creditData.lastUpdated}</p>
        <p>Next update: {creditData.nextUpdate}</p>
      </div>
    </div>
  )
}
