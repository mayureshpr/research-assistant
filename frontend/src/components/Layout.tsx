import { ReactNode, useState } from 'react'
import Navbar from './Navbar'
import Sidebar from './Sidebar'
import FileUpload from './FileUpload'

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  const [isUploadOpen, setIsUploadOpen] = useState(false)

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar onUploadClick={() => setIsUploadOpen(true)} />
      <div className="flex">
        <Sidebar onUploadClick={() => setIsUploadOpen(true)} />
        <main className="flex-1 p-6">
          <div className="max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
      
      {/* File Upload Modal */}
      <FileUpload 
        isOpen={isUploadOpen} 
        onClose={() => setIsUploadOpen(false)} 
      />
    </div>
  )
}