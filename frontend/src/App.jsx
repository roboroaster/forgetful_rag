import React, { useState } from 'react'
import Chat from './components/Chat'
import IngestModal from './components/IngestModal'
import RagTelemetry from './components/RagTelemetry'
import { Database, LayoutPanelLeft } from 'lucide-react'
import { AnimatePresence } from 'framer-motion'

function App() {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [telemetryLayout, setTelemetryLayout] = useState('sidebar') // 'sidebar' | 'statusbar'
  const [currentChunks, setCurrentChunks] = useState([])

  const toggleLayout = () => {
    setTelemetryLayout(prev => prev === 'sidebar' ? 'statusbar' : 'sidebar')
  }

  return (
    <div className="relative flex h-screen w-full flex-col bg-background text-foreground overflow-hidden">
      {/* Header */}
      <header className="flex h-14 items-center justify-between border-b border-border bg-background/50 px-6 backdrop-blur-md shrink-0">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground font-bold">
            F
          </div>
          <h1 className="text-lg font-semibold tracking-tight">Forgetful RAG</h1>
        </div>
        
        <div className="flex items-center gap-3">
          <button
            onClick={toggleLayout}
            className="flex items-center gap-2 rounded-md bg-secondary/50 border border-border px-3 py-1.5 text-sm font-medium hover:bg-secondary transition-colors"
            title="Toggle Telemetry Layout (Sidebar / Status Bar)"
          >
            <LayoutPanelLeft size={16} />
            <span className="hidden sm:inline">Toggle Telemetry</span>
          </button>

          <button
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 rounded-md bg-secondary px-3 py-1.5 text-sm font-medium hover:bg-secondary/80 transition-colors"
          >
            <Database size={16} />
            Manage Knowledge Base
          </button>
        </div>
      </header>

      {/* Main App Body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Chat Area */}
        <main className="flex-1 flex flex-col overflow-hidden relative">
          <Chat onContextUpdate={setCurrentChunks} />
          
          {/* Status Bar Telemetry (if active) */}
          {telemetryLayout === 'statusbar' && (
            <RagTelemetry currentChunks={currentChunks} layout="statusbar" />
          )}
        </main>

        {/* Sidebar Telemetry (if active) */}
        {telemetryLayout === 'sidebar' && (
          <RagTelemetry currentChunks={currentChunks} layout="sidebar" />
        )}
      </div>

      {/* Ingestion Modal */}
      <AnimatePresence>
        {isModalOpen && <IngestModal onClose={() => setIsModalOpen(false)} />}
      </AnimatePresence>
    </div>
  )
}

export default App
