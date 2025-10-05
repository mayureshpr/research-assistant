import axios from 'axios'
import type {
  DocumentResponse,
  SearchResponse,
  QueryResponse,
  RAGStats,
  HealthResponse
} from '../types/api'

// Create axios instance with base configuration
const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('API Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// Health check
export const healthCheck = async (): Promise<HealthResponse> => {
  const response = await api.get<HealthResponse>('/health')
  return response.data
}

// Document management
export const uploadDocument = async (file: File): Promise<DocumentResponse> => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post<DocumentResponse>('/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export const getDocuments = async (): Promise<DocumentResponse[]> => {
  const response = await api.get<DocumentResponse[]>('/documents/')
  return response.data
}

export const getDocument = async (documentId: string): Promise<DocumentResponse> => {
  const response = await api.get<DocumentResponse>(`/documents/${documentId}`)
  return response.data
}

export const deleteDocument = async (documentId: string): Promise<void> => {
  await api.delete(`/documents/${documentId}`)
}

// Search
export const searchDocuments = async (
  query: string,
  limit: number = 5,
  documentIds?: string[]
): Promise<SearchResponse> => {
  const params = new URLSearchParams({
    q: query,
    limit: limit.toString(),
  })
  
  if (documentIds && documentIds.length > 0) {
    params.append('doc_ids', documentIds.join(','))
  }
  
  const response = await api.get<SearchResponse>(`/search?${params}`)
  return response.data
}

// RAG Queries
export const queryDocuments = async (
  question: string,
  includeSources: boolean = true,
  maxSources: number = 3
): Promise<QueryResponse> => {
  const response = await api.post<QueryResponse>('/query', {
    question,
    include_sources: includeSources,
    max_sources: maxSources,
  })
  return response.data
}

export const queryDocumentsSimple = async (question: string): Promise<QueryResponse> => {
  const params = new URLSearchParams({
    q: question,
    sources: 'true',
    max_sources: '3',
  })
  
  const response = await api.get<QueryResponse>(`/query?${params}`)
  return response.data
}

// Statistics
export const getRAGStats = async (): Promise<RAGStats> => {
  const response = await api.get<RAGStats>('/stats')
  return response.data
}

export const getVectorStoreStats = async (): Promise<RAGStats> => {
  const response = await api.get<RAGStats>('/stats')
  return response.data
}

// Error handling utility
export const handleApiError = (error: any): string => {
  if (error.response?.data?.detail) {
    return error.response.data.detail
  }
  if (error.response?.data?.message) {
    return error.response.data.message
  }
  if (error.message) {
    return error.message
  }
  return 'An unexpected error occurred'
}

export default api