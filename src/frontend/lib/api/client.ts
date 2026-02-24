import axios, { AxiosError, AxiosInstance, AxiosRequestConfig } from 'axios'
import { AuthTokens, ApiError } from '@/types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

class ApiClient {
  private client: AxiosInstance
  private tokens: AuthTokens | null = null

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        if (this.tokens?.access_token) {
          config.headers.Authorization = `Bearer ${this.tokens.access_token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor to handle token refresh
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError<ApiError>) => {
        const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean }

        if (error.response?.status === 401 && !originalRequest._retry && this.tokens?.refresh_token) {
          originalRequest._retry = true
          try {
            const response = await this.refreshToken(this.tokens.refresh_token)
            this.setTokens(response)
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${response.access_token}`
            }
            return this.client(originalRequest)
          } catch (refreshError) {
            this.clearTokens()
            window.location.href = '/login'
            return Promise.reject(refreshError)
          }
        }

        return Promise.reject(error)
      }
    )
  }

  setTokens(tokens: AuthTokens) {
    this.tokens = tokens
    if (typeof window !== 'undefined') {
      try {
        localStorage.setItem('tokens', JSON.stringify(tokens))
      } catch (e) {
        console.error('Error saving tokens:', e)
      }
    }
  }

  getTokens(): AuthTokens | null {
    if (typeof window === 'undefined') return null
    try {
      const stored = localStorage.getItem('tokens')
      if (stored) {
        this.tokens = JSON.parse(stored)
        return this.tokens
      }
    } catch (e) {
      console.error('Error reading tokens:', e)
    }
    return null
  }

  clearTokens() {
    this.tokens = null
    if (typeof window !== 'undefined') {
      localStorage.removeItem('tokens')
    }
  }

  isAuthenticated(): boolean {
    return !!this.getTokens()
  }

  // Auth endpoints
  async login(username: string, password: string): Promise<AuthTokens> {
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)

    const response = await this.client.post<AuthTokens>('/api/v1/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    })
    this.setTokens(response.data)
    return response.data
  }

  async register(data: { email: string; password: string; full_name?: string; phone?: string }) {
    const response = await this.client.post('/api/v1/auth/register', data)
    return response.data
  }

  async logout() {
    try {
      await this.client.post('/api/v1/auth/logout')
    } finally {
      this.clearTokens()
    }
  }

  async refreshToken(refreshToken: string): Promise<AuthTokens> {
    const response = await this.client.post<AuthTokens>('/api/v1/auth/refresh', {
      refresh_token: refreshToken,
    })
    return response.data
  }

  async getCurrentUser() {
    const response = await this.client.get('/api/v1/auth/me')
    return response.data
  }

  // ML endpoints
  async predictDefault(features: Record<string, number>) {
    const response = await this.client.post('/api/v1/public/ml/predict', { features })
    return response.data
  }

  async getModelInfo() {
    const response = await this.client.get('/api/v1/public/ml/model-info')
    return response.data
  }

  // Credit Score endpoints
  async calculateCreditScore(data: Record<string, unknown>) {
    const response = await this.client.post('/api/v1/credit-score/calculate', data)
    return response.data
  }

  async getCreditHistory() {
    const response = await this.client.get('/api/v1/credit-score/history')
    return response.data
  }

  async getCustomerSegment() {
    const response = await this.client.get('/api/v1/credit-score/segment')
    return response.data
  }

  // Loan endpoints
  async getLoans() {
    const response = await this.client.get('/api/v1/loans')
    return response.data
  }

  async getLoan(id: number) {
    const response = await this.client.get(`/api/v1/loans/${id}`)
    return response.data
  }

  async createLoan(data: Record<string, unknown>) {
    const response = await this.client.post('/api/v1/loans', data)
    return response.data
  }

  async applyForLoan(loanId: number) {
    const response = await this.client.post(`/api/v1/loans/${loanId}/apply`)
    return response.data
  }

  // EMI endpoints
  async getEMIs() {
    const response = await this.client.get('/api/v1/emis')
    return response.data
  }

  async getUpcomingEMIs(days = 30) {
    const response = await this.client.get(`/api/v1/emis/upcoming?days=${days}`)
    return response.data
  }

  async getOverdueEMIs() {
    const response = await this.client.get('/api/v1/emis/overdue')
    return response.data
  }

  async payEMI(emiId: number, data: { amount: number; payment_mode: string; payment_reference: string }) {
    const response = await this.client.post(`/api/v1/emis/${emiId}/pay`, data)
    return response.data
  }

  async getEMIAnalytics() {
    const response = await this.client.get('/api/v1/emis/analytics')
    return response.data
  }

  // Generic request methods
  async get<T>(url: string, config?: AxiosRequestConfig) {
    const response = await this.client.get<T>(url, config)
    return response.data
  }

  async post<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
    const response = await this.client.post<T>(url, data, config)
    return response.data
  }

  async put<T>(url: string, data?: unknown, config?: AxiosRequestConfig) {
    const response = await this.client.put<T>(url, data, config)
    return response.data
  }

  async delete<T>(url: string, config?: AxiosRequestConfig) {
    const response = await this.client.delete<T>(url, config)
    return response.data
  }
}

export const apiClient = new ApiClient()
