import { useState, useRef } from 'react'
import { Upload, FileText, AlertCircle, CheckCircle, X } from 'lucide-react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { uploadDocument, handleApiError } from '../services/api'
import type { DocumentResponse } from '../types/api'

interface FileUploadProps {
  isOpen: boolean
  onClose: () => void
}

export default function FileUpload({ isOpen, onClose }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false)
  const [uploadProgress, setUploadProgress] = useState<number>(0)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const queryClient = useQueryClient()

  const uploadMutation = useMutation({
    mutationFn: uploadDocument,
    onSuccess: (data: DocumentResponse) => {
      // Invalidate documents query to refresh the list
      queryClient.invalidateQueries({ queryKey: ['documents'] })
      setUploadProgress(100)
      setTimeout(() => {
        onClose()
        setUploadProgress(0)
      }, 1500)
    },
    onError: (error) => {
      console.error('Upload failed:', error)
      setUploadProgress(0)
    }
  })

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0])
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFileUpload(e.target.files[0])
    }
  }

  const handleFileUpload = (file: File) => {
    // Validate file type
    const allowedTypes = [
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'application/msword'
    ]
    
    if (!allowedTypes.includes(file.type)) {
      alert('Please select a PDF or Word document (.pdf, .docx, .doc)')
      return
    }

    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      alert('File size must be less than 10MB')
      return
    }

    setUploadProgress(10)
    uploadMutation.mutate(file)
  }

  const openFileDialog = () => {
    fileInputRef.current?.click()
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Upload Document</h2>
          <button
            onClick={onClose}
            className="btn-ghost p-2"
            disabled={uploadMutation.isPending}
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Upload Area */}
        <div
          className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
            dragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-gray-400'
          } ${uploadMutation.isPending ? 'opacity-50 pointer-events-none' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          {uploadMutation.isPending ? (
            <div className="space-y-4">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto">
                <Upload className="h-6 w-6 text-primary-600 animate-pulse" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">Uploading...</p>
                <div className="mt-2 w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  ></div>
                </div>
              </div>
            </div>
          ) : uploadMutation.isSuccess ? (
            <div className="space-y-4">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mx-auto">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">Upload Complete!</p>
                <p className="text-xs text-gray-600">Document is being processed...</p>
              </div>
            </div>
          ) : uploadMutation.isError ? (
            <div className="space-y-4">
              <div className="w-12 h-12 bg-red-100 rounded-lg flex items-center justify-center mx-auto">
                <AlertCircle className="h-6 w-6 text-red-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">Upload Failed</p>
                <p className="text-xs text-red-600">
                  {handleApiError(uploadMutation.error)}
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center mx-auto">
                <FileText className="h-6 w-6 text-gray-400" />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-900">
                  Drop files here or click to browse
                </p>
                <p className="text-xs text-gray-600">
                  Supports PDF, Word documents (max 10MB)
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Browse Button */}
        {!uploadMutation.isPending && !uploadMutation.isSuccess && (
          <div className="mt-4">
            <button
              onClick={openFileDialog}
              className="btn-primary w-full px-4 py-2"
              disabled={uploadMutation.isPending}
            >
              <Upload className="h-4 w-4 mr-2" />
              Choose File
            </button>
          </div>
        )}

        {/* Retry Button */}
        {uploadMutation.isError && (
          <div className="mt-4">
            <button
              onClick={openFileDialog}
              className="btn-secondary w-full px-4 py-2"
            >
              Try Again
            </button>
          </div>
        )}

        {/* Hidden file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.doc,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,application/msword"
          onChange={handleFileSelect}
          className="hidden"
        />
      </div>
    </div>
  )
}