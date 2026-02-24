'use client'

import { useState } from 'react'
import Link from 'next/link'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { 
  ArrowLeft, 
  Wallet, 
  Home, 
  Car, 
  GraduationCap, 
  Briefcase,
  ChevronRight,
  CheckCircle2,
  Sparkles
} from 'lucide-react'

const loanTypes = [
  { id: 'personal', name: 'Personal Loan', icon: Wallet, maxAmount: 1000000, rate: '10.5%', features: ['No collateral required', 'Flexible repayment', 'Quick approval'] },
  { id: 'home', name: 'Home Loan', icon: Home, maxAmount: 50000000, rate: '8.5%', features: ['Long tenure up to 30 years', 'Tax benefits', 'Balance transfer option'] },
  { id: 'car', name: 'Car Loan', icon: Car, maxAmount: 5000000, rate: '9.0%', features: ['Up to 90% financing', 'Quick disbursal', 'Flexible EMI options'] },
  { id: 'education', name: 'Education Loan', icon: GraduationCap, maxAmount: 2000000, rate: '8.0%', features: ['Moratorium period', 'Tax benefits', 'No collateral up to 7.5L'] },
  { id: 'business', name: 'Business Loan', icon: Briefcase, maxAmount: 5000000, rate: '12.0%', features: ['Unsecured funding', 'Minimal documentation', 'Fast processing'] },
]

const steps = [
  { id: 1, name: 'Select Loan Type' },
  { id: 2, name: 'Loan Details' },
  { id: 3, name: 'Personal Information' },
  { id: 4, name: 'Review & Submit' },
]

export default function ApplyLoanPage() {
  const router = useRouter()
  const [currentStep, setCurrentStep] = useState(1)
  const [selectedLoan, setSelectedLoan] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [formData, setFormData] = useState({
    amount: '',
    tenure: '',
    purpose: '',
    employmentType: '',
    monthlyIncome: '',
    existingEmi: '',
  })

  const handleSubmit = async () => {
    setIsSubmitting(true)
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 2000))
    setIsSubmitting(false)
    // Redirect to success page or dashboard
    router.push('/dashboard/loans')
  }

  const selectedLoanType = loanTypes.find(l => l.id === selectedLoan)

  return (
    <div className="max-w-4xl mx-auto">
      {/* Header */}
      <div className="flex items-center gap-4 mb-8">
        <Link 
          href="/dashboard/loans"
          className="p-2 rounded-xl bg-slate-800/50 hover:bg-slate-800 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-white">Apply for Loan</h1>
          <p className="text-slate-400">Get instant approval with our AI-powered system</p>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          {steps.map((step, index) => (
            <div key={step.id} className="flex items-center flex-1">
              <div className={`
                w-10 h-10 rounded-full flex items-center justify-center font-semibold text-sm
                ${currentStep > step.id ? 'bg-emerald-500 text-white' : ''}
                ${currentStep === step.id ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white' : ''}
                ${currentStep < step.id ? 'bg-slate-800 text-slate-500' : ''}
              `}>
                {currentStep > step.id ? <CheckCircle2 className="w-5 h-5" /> : step.id}
              </div>
              <span className={`ml-3 text-sm font-medium ${currentStep >= step.id ? 'text-white' : 'text-slate-500'}`}>
                {step.name}
              </span>
              {index < steps.length - 1 && (
                <div className={`flex-1 h-1 mx-4 rounded-full ${currentStep > step.id ? 'bg-emerald-500/50' : 'bg-slate-800'}`} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Step 1: Select Loan Type */}
      {currentStep === 1 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          <h2 className="text-xl font-semibold text-white">Select Loan Type</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {loanTypes.map((loan) => {
              const Icon = loan.icon
              return (
                <button
                  key={loan.id}
                  onClick={() => setSelectedLoan(loan.id)}
                  className={`
                    glass-card text-left transition-all
                    ${selectedLoan === loan.id ? 'ring-2 ring-purple-500 bg-purple-500/10' : ''}
                  `}
                >
                  <div className="flex items-start gap-4">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500/20 to-blue-500/20 flex items-center justify-center flex-shrink-0">
                      <Icon className="w-6 h-6 text-purple-400" />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-1">
                        <h3 className="font-semibold text-white">{loan.name}</h3>
                        <span className="text-emerald-400 text-sm font-medium">{loan.rate}</span>
                      </div>
                      <p className="text-sm text-slate-400 mb-3">Up to ₹{(loan.maxAmount / 100000).toFixed(1)}L</p>
                      <div className="flex flex-wrap gap-2">
                        {loan.features.map((feature, i) => (
                          <span key={i} className="text-xs px-2 py-1 bg-slate-800/50 rounded-lg text-slate-400">
                            {feature}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </button>
              )
            })}
          </div>
          <div className="flex justify-end">
            <button
              onClick={() => setCurrentStep(2)}
              disabled={!selectedLoan}
              className="glass-button flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Continue
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </motion.div>
      )}

      {/* Step 2: Loan Details */}
      {currentStep === 2 && selectedLoanType && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          <h2 className="text-xl font-semibold text-white">Loan Details</h2>
          
          <div className="glass-card space-y-6">
            {/* Selected Loan Type Display */}
            <div className="flex items-center gap-4 p-4 bg-slate-800/30 rounded-xl">
              <selectedLoanType.icon className="w-8 h-8 text-purple-400" />
              <div>
                <p className="text-sm text-slate-400">Selected Loan</p>
                <p className="font-semibold text-white">{selectedLoanType.name}</p>
              </div>
            </div>

            {/* Amount Input */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Loan Amount (₹)
              </label>
              <div className="relative">
                <span className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400">₹</span>
                <input
                  type="number"
                  value={formData.amount}
                  onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                  className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 pl-10 pr-4 text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition-all"
                  placeholder={`Max ₹${(selectedLoanType.maxAmount / 100000).toFixed(1)}L`}
                  max={selectedLoanType.maxAmount}
                />
              </div>
              <input
                type="range"
                min="50000"
                max={selectedLoanType.maxAmount}
                step="10000"
                value={formData.amount || 50000}
                onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                className="w-full mt-3 accent-purple-500"
              />
            </div>

            {/* Tenure Input */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Loan Tenure (Months)
              </label>
              <select
                value={formData.tenure}
                onChange={(e) => setFormData({ ...formData, tenure: e.target.value })}
                className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white focus:outline-none focus:border-purple-500 transition-all"
              >
                <option value="">Select tenure</option>
                <option value="12">12 months</option>
                <option value="24">24 months</option>
                <option value="36">36 months</option>
                <option value="48">48 months</option>
                <option value="60">60 months</option>
                {selectedLoanType.id === 'home' && (
                  <>
                    <option value="120">10 years</option>
                    <option value="180">15 years</option>
                    <option value="240">20 years</option>
                    <option value="300">25 years</option>
                    <option value="360">30 years</option>
                  </>
                )}
              </select>
            </div>

            {/* Purpose */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Purpose of Loan
              </label>
              <textarea
                value={formData.purpose}
                onChange={(e) => setFormData({ ...formData, purpose: e.target.value })}
                className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 px-4 text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition-all resize-none"
                rows={3}
                placeholder="Briefly describe the purpose of this loan..."
              />
            </div>
          </div>

          {/* EMI Preview */}
          {formData.amount && formData.tenure && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              className="glass-card bg-gradient-to-r from-purple-500/10 to-blue-500/10"
            >
              <div className="flex items-center gap-3 mb-4">
                <Sparkles className="w-5 h-5 text-purple-400" />
                <h3 className="font-semibold text-white">Estimated EMI</h3>
              </div>
              <div className="grid grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-slate-400">Monthly EMI</p>
                  <p className="text-2xl font-bold text-white">
                    ₹{Math.round(parseInt(formData.amount) * (1 + parseFloat(selectedLoanType.rate) / 100) / parseInt(formData.tenure)).toLocaleString()}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Interest Rate</p>
                  <p className="text-2xl font-bold text-white">{selectedLoanType.rate}</p>
                </div>
                <div>
                  <p className="text-sm text-slate-400">Total Interest</p>
                  <p className="text-2xl font-bold text-white">
                    ₹{Math.round(parseInt(formData.amount) * parseFloat(selectedLoanType.rate) / 100).toLocaleString()}
                  </p>
                </div>
              </div>
            </motion.div>
          )}

          <div className="flex justify-between">
            <button
              onClick={() => setCurrentStep(1)}
              className="px-6 py-3 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 transition-all"
            >
              Back
            </button>
            <button
              onClick={() => setCurrentStep(3)}
              disabled={!formData.amount || !formData.tenure}
              className="glass-button flex items-center gap-2 disabled:opacity-50"
            >
              Continue
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </motion.div>
      )}

      {/* Steps 3 & 4 would continue similarly... */}
      {currentStep >= 3 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center py-16"
        >
          <div className="w-20 h-20 bg-gradient-to-br from-purple-500/20 to-blue-500/20 rounded-full flex items-center justify-center mx-auto mb-6">
            <CheckCircle2 className="w-10 h-10 text-emerald-400" />
          </div>
          <h2 className="text-2xl font-bold text-white mb-2">Coming Soon</h2>
          <p className="text-slate-400 mb-8">Full loan application flow will be implemented in the next update</p>
          <Link href="/dashboard/loans" className="glass-button">
            Back to Loans
          </Link>
        </motion.div>
      )}
    </div>
  )
}
