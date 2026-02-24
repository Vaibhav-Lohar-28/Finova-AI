'use client'

import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Send, 
  Bot, 
  User, 
  Sparkles, 
  ThumbsUp, 
  ThumbsDown, 
  Clock,
  BookOpen,
  Zap
} from 'lucide-react'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  sources?: Array<{
    title: string
    type: string
    relevance: number
  }>
  confidence?: string
}

const suggestedQuestions = [
  "What are the interest rates for personal loans?",
  "How is EMI calculated?",
  "What is a good credit score?",
  "What documents do I need for a home loan?",
  "How can I improve my credit score?",
  "What happens if I miss an EMI payment?",
]

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: "Hello! I'm Finova's AI Assistant. I can help you with questions about loans, EMIs, credit scores, and more. What would you like to know?",
      timestamp: new Date(),
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (content: string = input) => {
    if (!content.trim() || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content,
      timestamp: new Date(),
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    // Simulate API call (replace with actual API)
    await new Promise(resolve => setTimeout(resolve, 2000))

    const assistantMessage: Message = {
      id: (Date.now() + 1).toString(),
      role: 'assistant',
      content: `Based on our knowledge base, here's what I found about your question:

**${content}**

Our personal loans come with competitive interest rates starting from **10.5% per annum**. The actual rate depends on your credit score, income, and other factors.

Key features:
• No collateral required
• Flexible repayment tenure (12-60 months)
• Quick approval process
• Loan amounts up to ₹10 Lakhs

Would you like me to help you calculate your EMI or check your eligibility?`,
      timestamp: new Date(),
      sources: [
        { title: 'Personal Loan FAQ', type: 'documentation', relevance: 0.95 },
        { title: 'Interest Rate Guide', type: 'knowledge_base', relevance: 0.88 },
      ],
      confidence: 'high',
    }

    setMessages(prev => [...prev, assistantMessage])
    setIsLoading(false)
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="h-[calc(100vh-120px)] flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-blue-500 rounded-xl flex items-center justify-center">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white flex items-center gap-2">
              Finova AI Assistant
              <span className="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 text-xs rounded-full">
                🆓 FREE
              </span>
            </h1>
            <p className="text-slate-400 text-sm">Powered by local AI - Your data stays private</p>
          </div>
        </div>
        <div className="flex items-center gap-2 text-sm text-slate-500">
          <Zap className="w-4 h-4 text-yellow-400" />
          <span>Powered by Mistral (Local)</span>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 glass-card overflow-hidden flex flex-col">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          <AnimatePresence>
            {messages.map((message, index) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                className={`flex gap-4 ${message.role === 'user' ? 'flex-row-reverse' : ''}`}
              >
                {/* Avatar */}
                <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 ${
                  message.role === 'user' 
                    ? 'bg-gradient-to-br from-blue-500 to-purple-500' 
                    : 'bg-gradient-to-br from-emerald-500 to-teal-500'
                }`}>
                  {message.role === 'user' ? (
                    <User className="w-5 h-5 text-white" />
                  ) : (
                    <Bot className="w-5 h-5 text-white" />
                  )}
                </div>

                {/* Message Content */}
                <div className={`max-w-[80%] ${message.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`rounded-2xl px-5 py-3 ${
                    message.role === 'user'
                      ? 'bg-gradient-to-r from-purple-600 to-blue-600 text-white'
                      : 'bg-slate-800/50 text-slate-100 border border-slate-700'
                  }`}>
                    <p className="whitespace-pre-wrap">{message.content}</p>
                  </div>

                  {/* Sources & Meta */}
                  {message.role === 'assistant' && message.sources && (
                    <div className="mt-2 flex flex-wrap gap-2">
                      {message.sources.map((source, i) => (
                        <span 
                          key={i}
                          className="inline-flex items-center gap-1 px-2 py-1 bg-slate-800/50 rounded-lg text-xs text-slate-400"
                        >
                          <BookOpen className="w-3 h-3" />
                          {source.title}
                          <span className="text-emerald-400">({Math.round(source.relevance * 100)}%)</span>
                        </span>
                      ))}
                      {message.confidence && (
                        <span className={`px-2 py-1 rounded-lg text-xs ${
                          message.confidence === 'high' 
                            ? 'bg-emerald-500/20 text-emerald-400'
                            : message.confidence === 'medium'
                            ? 'bg-yellow-500/20 text-yellow-400'
                            : 'bg-slate-700 text-slate-400'
                        }`}>
                          {message.confidence} confidence
                        </span>
                      )}
                    </div>
                  )}

                  {/* Feedback Buttons */}
                  {message.role === 'assistant' && index > 0 && (
                    <div className="mt-2 flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button className="p-1 hover:bg-slate-800 rounded text-slate-500 hover:text-emerald-400 transition-colors">
                        <ThumbsUp className="w-4 h-4" />
                      </button>
                      <button className="p-1 hover:bg-slate-800 rounded text-slate-500 hover:text-red-400 transition-colors">
                        <ThumbsDown className="w-4 h-4" />
                      </button>
                    </div>
                  )}

                  <span className="text-xs text-slate-600 mt-1 block">
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {isLoading && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex gap-4"
            >
              <div className="w-10 h-10 rounded-full bg-gradient-to-br from-emerald-500 to-teal-500 flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <div className="bg-slate-800/50 rounded-2xl px-5 py-3 border border-slate-700">
                <div className="flex items-center gap-2">
                  <div className="flex gap-1">
                    <motion.div
                      animate={{ y: [0, -5, 0] }}
                      transition={{ duration: 0.5, repeat: Infinity, delay: 0 }}
                      className="w-2 h-2 bg-purple-500 rounded-full"
                    />
                    <motion.div
                      animate={{ y: [0, -5, 0] }}
                      transition={{ duration: 0.5, repeat: Infinity, delay: 0.1 }}
                      className="w-2 h-2 bg-purple-500 rounded-full"
                    />
                    <motion.div
                      animate={{ y: [0, -5, 0] }}
                      transition={{ duration: 0.5, repeat: Infinity, delay: 0.2 }}
                      className="w-2 h-2 bg-purple-500 rounded-full"
                    />
                  </div>
                  <span className="text-slate-400 text-sm">Thinking...</span>
                </div>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 border-t border-slate-800">
          <div className="relative">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about loans, EMIs, credit scores..."
              className="w-full bg-slate-900/50 border border-slate-700 rounded-xl py-3 pl-4 pr-12 text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 resize-none"
              rows={2}
              disabled={isLoading}
            />
            <button
              onClick={() => handleSend()}
              disabled={!input.trim() || isLoading}
              className="absolute right-3 bottom-3 p-2 bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg text-white disabled:opacity-50 disabled:cursor-not-allowed hover:opacity-90 transition-opacity"
            >
              <Send className="w-4 h-4" />
            </button>
          </div>

          {/* Suggested Questions */}
          {messages.length < 3 && (
            <div className="mt-4">
              <p className="text-xs text-slate-500 mb-2">Suggested questions:</p>
              <div className="flex flex-wrap gap-2">
                {suggestedQuestions.map((question, index) => (
                  <button
                    key={index}
                    onClick={() => handleSend(question)}
                    disabled={isLoading}
                    className="px-3 py-1.5 bg-slate-800/50 hover:bg-slate-800 rounded-lg text-xs text-slate-400 hover:text-white transition-colors text-left"
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Footer Info */}
      <div className="mt-4 flex items-center justify-center gap-6 text-xs text-slate-500">
        <span className="flex items-center gap-1">
          <Sparkles className="w-3 h-3" />
          AI responses are generated locally
        </span>
        <span className="flex items-center gap-1">
          <Clock className="w-3 h-3" />
          Response time: ~2-3 seconds
        </span>
      </div>
    </div>
  )
}
