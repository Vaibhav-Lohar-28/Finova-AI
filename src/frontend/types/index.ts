export interface User {
  id: number
  email: string
  full_name: string | null
  phone: string | null
  role: 'customer' | 'agent' | 'admin' | 'manager'
  is_active: boolean
  is_verified: boolean
  credit_score: number | null
  created_at: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface LoginCredentials {
  username: string
  password: string
}

export interface RegisterData {
  email: string
  password: string
  full_name?: string
  phone?: string
}

export interface Loan {
  id: number
  user_id: number
  application_number: string
  loan_type: string
  amount: number
  interest_rate: number
  term_months: number
  monthly_emi: number
  status: 'draft' | 'submitted' | 'under_review' | 'approved' | 'rejected' | 'disbursed' | 'closed'
  purpose: string
  created_at: string
  updated_at: string
}

export interface EMI {
  id: number
  loan_id: number
  emi_number: number
  amount: number
  due_date: string
  status: 'pending' | 'paid' | 'overdue' | 'partial'
  paid_amount: number | null
  paid_date: string | null
  penalty_amount: number
  days_overdue: number
}

export interface CreditScoreResult {
  score: number
  range: string
  rating: string
  factors: CreditFactor[]
  default_probability: number
  risk_category: string
  recommendations: string[]
  improvement_tips: string[]
  calculated_at: string
  model_version: string
}

export interface CreditFactor {
  name: string
  weight: number
  score_contribution: number
  rating: string
  details: string
}

export interface PredictionResult {
  default_probability: number
  will_default: boolean
  risk_category: string
  confidence: number
  missing_features?: string[]
}

export interface ApiError {
  detail: string
  status_code?: number
}
