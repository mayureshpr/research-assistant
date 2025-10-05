import { useState, useRef, useEffect } from 'react'
import { Send, FileText, User, Bot, AlertCircle } from 'lucide-react'
import { useMutation } from '@tanstack/react-query'
import { queryDocuments, handleApiError } from '../services/api'
import type { SourceInfo } from '../types/api'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  sources?: SourceInfo[]
  confidence?: number
  model_used?: string
  error?: boolean
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hello! I\'m your research assistant. Ask me anything about your uploaded documents, and I\'ll provide answers with source citations.',
      timestamp: new Date(),
    }
  ])
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Mutation for querying documents
  const queryMutation = useMutation({
    mutationFn: (question: string) => queryDocuments(question, true, 3),
    onSuccess: (data) => {
      const assistantMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: data.answer,
        timestamp: new Date(),
        sources: data.sources,
        confidence: data.confidence,
        model_used: data.model_used
      }
      setMessages(prev => [...prev, assistantMessage])
    },
    onError: (error) => {
      const errorMessage: Message = {
        id: Date.now().toString(),
        role: 'assistant',
        content: `Sorry, I encountered an error: ${handleApiError(error)}`,
        timestamp: new Date(),
        error: true
      }
      setMessages(prev => [...prev, errorMessage])
    }
  })
  
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }
  
  useEffect(() => {
    scrollToBottom()
  }, [messages])
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || queryMutation.isPending) return
    
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    }
    
    setMessages(prev => [...prev, userMessage])
    const question = input
    setInput('')
    
    // Execute the query mutation
    queryMutation.mutate(question)
  }
  
  return (
    <div className="flex flex-col h-screen max-h-[calc(100vh-8rem)]">
      {/* Header */}
      <div className="border-b border-gray-200 pb-4 mb-4">
        <h1 className="text-2xl font-bold text-gray-900">Chat</h1>
        <p className="text-gray-600">Ask questions about your documents</p>
      </div>
      
      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`flex max-w-3xl space-x-3 ${message.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}`}>
              {/* Avatar */}
              <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                message.role === 'user' ? 'bg-primary-600' : 'bg-gray-600'
              }`}>
                {message.role === 'user' ? (
                  <User className="h-4 w-4 text-white" />
                ) : (
                  <Bot className="h-4 w-4 text-white" />
                )}
              </div>
              
              {/* Message content */}
              <div className={`flex-1 space-y-2 ${message.role === 'user' ? 'text-right' : ''}`}>
                <div className={`inline-block p-4 rounded-lg ${
                  message.role === 'user' 
                    ? 'bg-primary-600 text-white' 
                    : message.error
                    ? 'bg-red-50 border border-red-200'
                    : 'bg-white border border-gray-200'
                }`}>
                  {message.error && (
                    <div className="flex items-center space-x-2 mb-2">
                      <AlertCircle className="h-4 w-4 text-red-500" />
                      <span className="text-sm font-medium text-red-700">Error</span>
                    </div>
                  )}
                  <p className={`text-sm ${message.error ? 'text-red-700' : ''}`}>
                    {message.content}
                  </p>
                  
                  {/* Show confidence and model info for successful responses */}
                  {message.role === 'assistant' && !message.error && message.confidence !== undefined && (
                    <div className="mt-2 text-xs text-gray-500">
                      Confidence: {Math.round(message.confidence * 100)}% • {message.model_used}
                    </div>
                  )}
                </div>
                
                {/* Sources */}
                {message.sources && (
                  <div className="space-y-2">
                    <p className="text-xs text-gray-500 font-medium">Sources:</p>
                    {message.sources.map((source, index) => (
                      <div key={index} className="bg-gray-50 p-3 rounded-lg border">
                        <div className="flex items-center space-x-2 mb-2">
                          <FileText className="h-4 w-4 text-gray-400" />
                          <span className="text-sm font-medium text-gray-700">
                            {source.filename}
                          </span>
                          <span className="text-xs text-gray-500">
                            ({Math.round(source.score * 100)}% match)
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 italic">
                          "{source.content.length > 200 ? source.content.substring(0, 200) + '...' : source.content}"
                        </p>
                      </div>
                    ))}
                  </div>
                )}
                
                <p className="text-xs text-gray-400">
                  {message.timestamp.toLocaleTimeString()}
                </p>
              </div>
            </div>
          </div>
        ))}
        
        {/* Loading indicator */}
        {queryMutation.isPending && (
          <div className="flex justify-start">
            <div className="flex space-x-3 max-w-3xl">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-600 flex items-center justify-center">
                <Bot className="h-4 w-4 text-white" />
              </div>
              <div className="bg-white border border-gray-200 p-4 rounded-lg">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                </div>
                <p className="text-xs text-gray-500 mt-2">Searching documents...</p>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      {/* Input form */}
      <form onSubmit={handleSubmit} className="flex space-x-4">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about your documents..."
          className="input flex-1"
          disabled={queryMutation.isPending}
        />
        <button
          type="submit"
          disabled={queryMutation.isPending || !input.trim()}
          className="btn-primary px-4 py-2"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  )
}