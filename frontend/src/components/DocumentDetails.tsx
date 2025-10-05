import { X, FileText, Calendar, Package, Download, Trash2 } from 'lucide-react'

interface Document {
  id: string
  filename: string
  type: string
  size: string
  uploadDate: string
  status: string
  chunks: number
}

interface DocumentDetailsProps {
  document: Document | null
  isOpen: boolean
  onClose: () => void
  onDelete?: (documentId: string) => void
}

export default function DocumentDetails({ 
  document, 
  isOpen, 
  onClose, 
  onDelete 
}: DocumentDetailsProps) {
  if (!isOpen || !document) return null

  // Format upload date for better display
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  // Get status color based on document status
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'processed':
        return 'text-green-600 bg-green-100'
      case 'processing':
        return 'text-yellow-600 bg-yellow-100'
      case 'failed':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-2xl mx-4 max-h-[80vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-start justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <FileText className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-900">{document.filename}</h2>
              <p className="text-sm text-gray-600">{document.type} • {document.size}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="btn-ghost p-2"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Status Badge */}
        <div className="mb-6">
          <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(document.status)}`}>
            {document.status.charAt(0).toUpperCase() + document.status.slice(1)}
          </span>
        </div>

        {/* Document Information */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-gray-900 mb-2">Document Information</h3>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">File Type</span>
                  <span className="text-sm font-medium">{document.type}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">File Size</span>
                  <span className="text-sm font-medium">{document.size}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Document ID</span>
                  <span className="text-sm font-medium font-mono">{document.id}</span>
                </div>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-medium text-gray-900 mb-2">Processing Information</h3>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Status</span>
                  <span className="text-sm font-medium">{document.status}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Text Chunks</span>
                  <span className="text-sm font-medium">{document.chunks}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Upload Date</span>
                  <span className="text-sm font-medium">{formatDate(document.uploadDate)}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Processing Details */}
        {document.status === 'processed' && (
          <div className="mb-6 p-4 bg-green-50 rounded-lg">
            <h3 className="text-sm font-medium text-green-900 mb-2">Processing Complete</h3>
            <p className="text-sm text-green-700">
              Document has been successfully processed and indexed. It contains {document.chunks} text chunks 
              and is ready for search and querying.
            </p>
          </div>
        )}

        {document.status === 'processing' && (
          <div className="mb-6 p-4 bg-yellow-50 rounded-lg">
            <h3 className="text-sm font-medium text-yellow-900 mb-2">Processing in Progress</h3>
            <p className="text-sm text-yellow-700">
              Document is currently being processed and indexed. This may take a few minutes depending on the file size.
            </p>
          </div>
        )}

        {document.status === 'failed' && (
          <div className="mb-6 p-4 bg-red-50 rounded-lg">
            <h3 className="text-sm font-medium text-red-900 mb-2">Processing Failed</h3>
            <p className="text-sm text-red-700">
              There was an error processing this document. You may try re-uploading the file or contact support.
            </p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex items-center justify-between pt-4 border-t border-gray-200">
          <div className="flex space-x-3">
            <button className="btn-secondary px-4 py-2">
              <Download className="h-4 w-4 mr-2" />
              Download
            </button>
            <button className="btn-secondary px-4 py-2">
              <Calendar className="h-4 w-4 mr-2" />
              View History
            </button>
          </div>
          
          {onDelete && (
            <button 
              onClick={() => onDelete(document.id)}
              className="btn-ghost text-red-600 hover:bg-red-50 px-4 py-2"
            >
              <Trash2 className="h-4 w-4 mr-2" />
              Delete
            </button>
          )}
        </div>
      </div>
    </div>
  )
}