import { Search, Settings, User } from 'lucide-react'

interface NavbarProps {
  onUploadClick: () => void
}

export default function Navbar({ onUploadClick }: NavbarProps) {
  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <h1 className="text-xl font-semibold text-gray-900">
            Research Assistant
          </h1>
          <span className="px-2 py-1 text-xs font-medium bg-primary-100 text-primary-700 rounded-full">
            Beta
          </span>
        </div>
        
        <div className="flex items-center space-x-4">
          {/* Search bar */}
          <div className="relative">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <Search className="h-4 w-4 text-gray-400" />
            </div>
            <input
              type="text"
              placeholder="Search documents..."
              className="input pl-10 w-64"
            />
          </div>
          
          {/* Action buttons */}
          <button className="btn-ghost p-2">
            <Settings className="h-5 w-5" />
          </button>
          <button className="btn-ghost p-2">
            <User className="h-5 w-5" />
          </button>
        </div>
      </div>
    </nav>
  )
}