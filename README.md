# Personal Research Assistant with Multi-Modal RAG

A sophisticated document analysis and querying system built with FastAPI, React, and LlamaIndex. Upload documents (PDF/Word) and ask intelligent questions with AI-powered responses and source citations.

## 🚀 Features

- **Document Upload & Processing**: Support for PDF and Word documents with automatic text extraction
- **Vector Search**: ChromaDB-powered semantic search with OpenAI embeddings
- **RAG Pipeline**: LlamaIndex integration for intelligent question answering
- **Chat Interface**: Real-time conversational interface with source citations
- **Document Management**: Upload, view, and manage document collections
- **Source Attribution**: Every response includes relevant source citations with confidence scores

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Client  │    │  FastAPI Server │    │  Vector Store   │
│                 │    │                 │    │                 │
│  • File Upload  │◄──►│  • Document API │◄──►│  • ChromaDB     │
│  • Chat UI      │    │  • RAG Pipeline │    │  • OpenAI       │
│  • Document Mgmt│    │  • Search API   │    │  • Embeddings   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.9+ and Poetry
- **OpenAI API Key** for embeddings and LLM

## 🛠️ Installation & Setup

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Install dependencies with Poetry:**
   ```bash
   poetry install
   ```

3. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

4. **Configure environment variables in `.env`:**
   ```env
   # Required: OpenAI API key for embeddings and chat
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Optional: Application settings
   APP_NAME="Research Assistant API"
   DEBUG=false
   HOST=0.0.0.0
   PORT=8000
   
   # Storage paths
   UPLOAD_DIR=./uploads
   VECTOR_STORE_DIR=./vector_store
   
   # CORS settings
   ALLOWED_ORIGINS_STR=http://localhost:3000,http://localhost:3001
   ```

5. **Start the backend server:**
   ```bash
   poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

   The API will be available at: http://localhost:8000

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at: http://localhost:3000

## 📚 API Documentation

### Core Endpoints

#### Document Management
- `POST /api/v1/documents/upload` - Upload and process documents
- `GET /api/v1/documents/` - List all documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document

#### RAG Queries
- `POST /api/v1/query` - Ask questions about documents
- `GET /api/v1/query?q=question` - Simple query endpoint
- `GET /api/v1/stats` - Get RAG pipeline statistics

#### Search
- `POST /api/v1/search` - Semantic document search
- `GET /api/v1/search?q=query` - Simple search endpoint

#### Health Check
- `GET /api/v1/health` - API health status

### Interactive API Docs
Visit http://localhost:8000/docs for Swagger UI documentation when the server is running.

## 💻 Usage Guide

### 1. Upload Documents
- Navigate to the Documents tab or use the Upload button in the sidebar
- Drag and drop or select PDF/Word files (max 10MB)
- Documents are automatically processed and indexed

### 2. Query Documents
- Go to the Chat tab
- Ask questions about your uploaded documents
- Receive AI-generated answers with source citations
- View confidence scores and source snippets

### 3. Search Documents
- Use semantic search to find relevant document sections
- Filter by specific documents if needed
- Review similarity scores and source content

## 🔧 Configuration

### Backend Configuration
All settings are managed through environment variables in `.env`:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_key_here

# Server Settings
HOST=0.0.0.0
PORT=8000
DEBUG=false

# Storage Configuration
UPLOAD_DIR=./uploads
VECTOR_STORE_DIR=./vector_store
DATABASE_URL=sqlite:///./research_assistant.db

# CORS Settings
ALLOWED_ORIGINS_STR=http://localhost:3000
```

### Frontend Configuration
The frontend automatically connects to the backend API running on port 8000.

## 🎯 Key Technologies

### Backend Stack
- **FastAPI**: Modern Python web framework
- **LlamaIndex**: RAG pipeline and document processing
- **ChromaDB**: Vector database for embeddings
- **OpenAI**: Embeddings (text-embedding-ada-002) and LLM (GPT-3.5-turbo)
- **pdfplumber**: PDF text extraction
- **python-docx**: Word document processing

### Frontend Stack
- **React 18**: UI framework with hooks
- **TypeScript**: Type-safe development
- **Vite**: Fast build tool and dev server
- **TailwindCSS**: Utility-first styling
- **React Query**: Server state management
- **React Router**: Client-side routing

## 📁 Project Structure

```
research-assistant/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Configuration
│   │   ├── models/        # Data models
│   │   └── services/      # Business logic
│   ├── uploads/           # Uploaded files
│   ├── vector_store/      # ChromaDB data
│   └── pyproject.toml     # Dependencies
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API clients
│   │   └── types/         # TypeScript types
│   └── package.json       # Dependencies
└── README.md
```

## 🚀 Deployment

### Local Development
Both frontend and backend can run simultaneously for development:

```bash
# Terminal 1: Backend
cd backend && poetry run uvicorn app.main:app --reload

# Terminal 2: Frontend  
cd frontend && npm run dev
```

### Production Deployment
For production deployment, consider:

1. **Backend**: Use production WSGI server like Gunicorn
2. **Frontend**: Build static files with `npm run build`
3. **Environment**: Set proper environment variables
4. **Database**: Consider PostgreSQL for production
5. **Storage**: Use cloud storage for uploaded files

## 🔍 Troubleshooting

### Common Issues

**Backend won't start:**
- Check Python version (3.9+ required)
- Verify Poetry installation
- Ensure all dependencies are installed

**OpenAI API errors:**
- Verify API key is correctly set in `.env`
- Check API key has sufficient credits
- Ensure proper environment file loading

**Frontend API connection issues:**
- Verify backend is running on port 8000
- Check CORS configuration in backend
- Ensure API base URL is correct

**File upload failures:**
- Check file size (max 10MB)
- Verify file type (PDF, DOC, DOCX only)
- Ensure upload directory exists and is writable

### Debug Mode
Enable debug mode for detailed error messages:
```env
DEBUG=true
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with proper documentation
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🔮 Future Enhancements

- **Multi-modal Support**: Images, tables, charts
- **Advanced RAG**: Conversation memory, query expansion
- **Collaboration**: User management, shared documents
- **Analytics**: Usage statistics, performance metrics
- **Export**: Generate reports and summaries
- **Mobile**: Responsive design improvements

---

For questions or issues, please create an issue in the repository or contact the development team.