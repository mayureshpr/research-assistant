# API Documentation

## Overview

The Research Assistant API provides endpoints for document management, semantic search, and RAG-based querying. All endpoints return JSON responses and support CORS for frontend integration.

**Base URL:** `http://localhost:8000/api/v1`

## Authentication

Currently, no authentication is required. In production, consider implementing API keys or OAuth.

## Error Handling

All endpoints return standard HTTP status codes:
- `200` - Success
- `400` - Bad Request
- `404` - Not Found  
- `422` - Validation Error
- `500` - Internal Server Error

Error responses follow this format:
```json
{
  "detail": "Error description"
}
```

## Endpoints

### Health Check

#### GET `/health`
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "app_name": "Research Assistant API",
  "version": "0.1.0",
  "message": "Research Assistant API is running"
}
```

### Document Management

#### POST `/documents/upload`
Upload and process a document.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

**Response:**
```json
{
  "id": "uuid-string",
  "filename": "document.pdf",
  "file_type": "pdf",
  "file_size": 1024000,
  "status": "completed",
  "upload_time": "2024-01-04T10:30:00Z",
  "processing_time": "2024-01-04T10:30:15Z",
  "chunk_count": 25,
  "page_count": 10
}
```

#### GET `/documents/`
List all uploaded documents.

**Response:**
```json
[
  {
    "id": "uuid-1",
    "filename": "document1.pdf",
    "file_type": "pdf",
    "file_size": 1024000,
    "status": "completed",
    "upload_time": "2024-01-04T10:30:00Z",
    "chunk_count": 25
  }
]
```

#### GET `/documents/{document_id}`
Get details for a specific document.

**Response:**
```json
{
  "id": "uuid-string",
  "filename": "document.pdf",
  "file_type": "pdf",
  "file_size": 1024000,
  "status": "completed",
  "upload_time": "2024-01-04T10:30:00Z",
  "processing_time": "2024-01-04T10:30:15Z",
  "chunk_count": 25,
  "page_count": 10
}
```

#### DELETE `/documents/{document_id}`
Delete a document and its associated data.

**Response:**
```json
{
  "message": "Document uuid-string deleted successfully"
}
```

### RAG Queries

#### POST `/query`
Ask questions about uploaded documents.

**Request Body:**
```json
{
  "question": "What is the main conclusion of the research?",
  "include_sources": true,
  "max_sources": 3,
  "document_ids": ["uuid-1", "uuid-2"]  // Optional filter
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the key findings?",
    "include_sources": true,
    "max_sources": 3
  }'
```

**Response:**
```json
{
  "question": "What are the key findings?",
  "answer": "Based on the analysis of the documents, the key findings include...",
  "sources": [
    {
      "chunk_id": "doc1_chunk_5",
      "content": "The research shows significant improvements...",
      "score": 0.89,
      "filename": "research_paper.pdf",
      "document_id": "uuid-1",
      "title": "Research Paper 2024",
      "chunk_index": 5
    }
  ],
  "confidence": 0.85,
  "model_used": "gpt-3.5-turbo",
  "response_time_ms": 1250.5
}
```

#### GET `/query`
Simple query endpoint for quick questions.

**Parameters:**
- `q` (required): Question string
- `sources` (optional): Include sources (default: true)
- `max_sources` (optional): Maximum sources to return (default: 3)

**Example:**
```bash
curl "http://localhost:8000/api/v1/query?q=What%20is%20the%20methodology&sources=true&max_sources=2"
```

### Search

#### POST `/search`
Semantic search across documents.

**Request Body:**
```json
{
  "query": "machine learning algorithms",
  "num_results": 5,
  "document_ids": ["uuid-1"]  // Optional filter
}
```

**Response:**
```json
{
  "query": "machine learning algorithms",
  "results": [
    {
      "chunk_id": "doc1_chunk_3",
      "content": "Machine learning algorithms are computational methods...",
      "similarity_score": 0.92,
      "document_id": "uuid-1",
      "filename": "ml_paper.pdf",
      "title": "ML Research",
      "chunk_index": 3
    }
  ],
  "total_results": 5,
  "search_time_ms": 45.2
}
```

#### GET `/search`
Simple search endpoint.

**Parameters:**
- `q` (required): Search query
- `limit` (optional): Number of results (default: 5)
- `doc_ids` (optional): Comma-separated document IDs

**Example:**
```bash
curl "http://localhost:8000/api/v1/search?q=neural%20networks&limit=3"
```

### Statistics

#### GET `/stats`
Get RAG pipeline statistics.

**Response:**
```json
{
  "total_chunks": 150,
  "estimated_documents": 8,
  "index_type": "VectorStoreIndex",
  "vector_store": "ChromaDB",
  "embedding_model": "text-embedding-ada-002",
  "llm_model": "gpt-3.5-turbo"
}
```

## Response Models

### DocumentResponse
```typescript
interface DocumentResponse {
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
```

### QueryResponse
```typescript
interface QueryResponse {
  question: string
  answer: string
  sources: SourceInfo[]
  confidence: number
  model_used: string
  response_time_ms: number
}
```

### SourceInfo
```typescript
interface SourceInfo {
  chunk_id: string
  content: string
  score: number
  filename: string
  document_id: string
  title?: string
  chunk_index: number
}
```

### SearchResponse
```typescript
interface SearchResponse {
  query: string
  results: SearchResult[]
  total_results: number
  search_time_ms: number
}
```

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider:
- Request rate limits per IP
- Upload size limits (currently 10MB)
- Query complexity limits

## WebSocket Support

WebSocket endpoints for real-time features are planned for future releases:
- Live document processing status
- Real-time query streaming
- Collaborative features

## SDK and Client Libraries

Currently, the frontend React application serves as the primary client. Future SDKs planned:
- Python SDK
- Node.js SDK
- REST client examples

## Testing

Use the interactive API documentation at `http://localhost:8000/docs` to test endpoints directly in your browser.

## Support

For API issues or questions:
1. Check the server logs for detailed error messages
2. Verify your OpenAI API key configuration
3. Ensure all dependencies are properly installed
4. Review the troubleshooting section in README.md