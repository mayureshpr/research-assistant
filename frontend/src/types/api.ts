// API response types matching the backend

export interface DocumentResponse {
  id: string
  filename: string
  file_type: 'pdf' | 'docx' | 'doc'
  file_size: number
  status: 'uploading' | 'processing' | 'completed' | 'failed'
  upload_time: string
  processing_time?: string
  page_count?: number
  chunk_count?: number
  error_message?: string
}

export interface SearchResult {
  chunk_id: string
  content: string
  similarity_score: number
  document_id: string
  filename: string
  title?: string
  chunk_index: number
}

export interface SearchResponse {
  query: string
  results: SearchResult[]
  total_results: number
  search_time_ms: number
}

export interface SourceInfo {
  chunk_id: string
  content: string
  score: number
  filename: string
  document_id: string
  title?: string
  chunk_index: number
}

export interface QueryResponse {
  question: string
  answer: string
  sources: SourceInfo[]
  confidence: number
  model_used: string
  response_time_ms: number
}

export interface RAGStats {
  total_chunks: number
  estimated_documents: number
  index_type: string
  vector_store: string
  embedding_model: string
  llm_model: string
}

export interface HealthResponse {
  status: string
  app_name: string
  version: string
  message: string
}