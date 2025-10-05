import { useState } from 'react'
import { Upload, FileText, Search, Filter, MoreVertical } from 'lucide-react'
import FileUpload from '../components/FileUpload'
import DocumentDetails from '../components/DocumentDetails'

// Document interface for type safety
interface Document {
  id: string
  filename: string
  type: string
  size: string
  uploadDate: string
  status: string
  chunks: number
}

export default function DocumentsPage() {
  const [isUploadOpen, setIsUploadOpen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedDocument, setSelectedDocument] = useState<Document | null>(null)
  const [isDetailsOpen, setIsDetailsOpen] = useState(false)
  
  // Handler for viewing document details
  const handleViewDetails = (document: Document) => {
    setSelectedDocument(document)
    setIsDetailsOpen(true)
  }

  // Handler for deleting document
  const handleDeleteDocument = (documentId: string) => {
    console.log('Delete document:', documentId)
    // TODO: Implement actual delete functionality with API call
    setIsDetailsOpen(false)
  }

  // Mock data - will be replaced with API calls
  const documents: Document[] = [
    {
      id: '1',
      filename: 'Research Paper 2024.pdf',
      type: 'PDF',
      size: '2.3 MB',
      uploadDate: '2024-01-04',
      status: 'processed',
      chunks: 15,
    },
    {
      id: '2',
      filename: 'Market Analysis.docx',
      type: 'Word',
      size: '1.8 MB',
      uploadDate: '2024-01-03',
      status: 'processed',
      chunks: 12,
    },
    {
      id: '3',
      filename: 'Technical Specification.pdf',
      type: 'PDF',
      size: '856 KB',
      uploadDate: '2024-01-02',
      status: 'processing',
      chunks: 0,
    },
  ]
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Documents</h1>
          <p className="text-gray-600">Manage and search your uploaded documents</p>
        </div>
        <button 
          className="btn-primary px-4 py-2"
          onClick={() => setIsUploadOpen(true)}
        >
          <Upload className="h-4 w-4 mr-2" />
          Upload Document
        </button>
      </div>
      
      {/* Search and filters */}
      <div className="flex items-center space-x-4">
        <div className="relative flex-1 max-w-md">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search className="h-4 w-4 text-gray-400" />
          </div>
          <input
            type="text"
            placeholder="Search documents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input pl-10 w-full"
          />
        </div>
        <button className="btn-secondary px-4 py-2">
          <Filter className="h-4 w-4 mr-2" />
          Filter
        </button>
      </div>
      
      {/* Documents grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {documents.map((doc) => (
          <div key={doc.id} className="card p-6 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-blue-100 rounded-lg">
                  <FileText className="h-5 w-5 text-blue-600" />
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-gray-900 truncate">
                    {doc.filename}
                  </h3>
                  <p className="text-sm text-gray-500">{doc.type} • {doc.size}</p>
                </div>
              </div>
              <button className="btn-ghost p-1">
                <MoreVertical className="h-4 w-4" />
              </button>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Status</span>
                <span className={`font-medium ${
                  doc.status === 'processed' ? 'text-green-600' : 
                  doc.status === 'processing' ? 'text-yellow-600' : 'text-red-600'
                }`}>
                  {doc.status.charAt(0).toUpperCase() + doc.status.slice(1)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Chunks</span>
                <span className="font-medium">{doc.chunks}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Uploaded</span>
                <span className="font-medium">{doc.uploadDate}</span>
              </div>
            </div>
            
            <div className="mt-4 pt-4 border-t border-gray-200">
              <button 
                className="btn-ghost text-sm w-full"
                onClick={() => handleViewDetails(doc)}
              >
                View Details
              </button>
            </div>
          </div>
        ))}
      </div>
      
      {/* Empty state */}
      {documents.length === 0 && (
        <div className="text-center py-12">
          <div className="mx-auto w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center mb-4">
            <FileText className="h-6 w-6 text-gray-400" />
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">No documents yet</h3>
          <p className="text-gray-600 mb-4">Upload your first document to get started</p>
          <button 
            className="btn-primary px-4 py-2"
            onClick={() => setIsUploadOpen(true)}
          >
            <Upload className="h-4 w-4 mr-2" />
            Upload Document
          </button>
        </div>
      )}
      
      {/* File Upload Modal */}
      <FileUpload 
        isOpen={isUploadOpen} 
        onClose={() => setIsUploadOpen(false)} 
      />

      {/* Document Details Modal */}
      <DocumentDetails
        document={selectedDocument}
        isOpen={isDetailsOpen}
        onClose={() => setIsDetailsOpen(false)}
        onDelete={handleDeleteDocument}
      />
    </div>
  )
}