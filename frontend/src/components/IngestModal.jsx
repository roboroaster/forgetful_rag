import React, { useState, useRef } from 'react'
import { X, Upload, FileText, CheckCircle2, AlertCircle, Loader2, FileUp } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { ingestDocument, ingestFile } from '../api'

const IngestModal = ({ onClose }) => {
  const [activeTab, setActiveTab] = useState('text') // 'text' or 'file'
  const [sourceName, setSourceName] = useState('')
  const [content, setContent] = useState('')
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('idle') // idle, loading, success, error
  const [result, setResult] = useState(null)
  const [errorMsg, setErrorMsg] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  const handleSubmitText = async (e) => {
    e.preventDefault()
    if (!content.trim()) return

    setStatus('loading')
    try {
      const data = await ingestDocument(
        content,
        sourceName.trim() || `doc_${new Date().getTime()}`
      )
      setResult(data)
      setStatus('success')
      setContent('')
      setSourceName('')
    } catch (err) {
      setErrorMsg(err.message || 'Failed to ingest document')
      setStatus('error')
    }
  }

  const handleSubmitFile = async (e) => {
    e.preventDefault()
    if (!file) return

    setStatus('loading')
    try {
      const data = await ingestFile(file)
      setResult(data)
      setStatus('success')
      setFile(null)
    } catch (err) {
      setErrorMsg(err.message || 'Failed to ingest file')
      setStatus('error')
    }
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    setIsDragging(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setIsDragging(false)
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFile(e.dataTransfer.files[0])
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0])
    }
  }

  const resetForm = () => {
    setStatus('idle')
    setContent('')
    setSourceName('')
    setFile(null)
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 20 }}
        className="w-full max-w-2xl overflow-hidden rounded-2xl border border-border bg-background shadow-2xl flex flex-col max-h-[90vh]"
      >
        <div className="flex items-center justify-between border-b border-border p-4 bg-secondary/30 shrink-0">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md bg-secondary border border-border">
              <Upload size={18} />
            </div>
            <h2 className="text-lg font-semibold">Manage Knowledge Base</h2>
          </div>
          <button onClick={onClose} className="rounded-md p-1.5 hover:bg-secondary text-muted-foreground hover:text-foreground transition-colors">
            <X size={20} />
          </button>
        </div>

        <div className="overflow-y-auto p-6 flex-1 flex flex-col">
          {status === 'success' && result ? (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center justify-center py-8 text-center flex-1">
              <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-500/20 text-green-400">
                <CheckCircle2 size={32} />
              </div>
              <h3 className="text-xl font-medium mb-2">Ingestion Complete</h3>
              <p className="text-muted-foreground mb-6">
                Successfully processed and vectorized into <strong>{result.total_chunks}</strong> chunks.
              </p>
              <button 
                onClick={resetForm}
                className="rounded-full bg-secondary px-6 py-2 text-sm font-medium hover:bg-secondary/80 transition-colors"
              >
                Ingest Another Document
              </button>
            </motion.div>
          ) : (
            <div className="flex flex-col h-full">
              <div className="flex bg-secondary/50 p-1 rounded-lg mb-6 shrink-0">
                <button
                  className={`flex-1 py-2 text-sm font-medium rounded-md transition-all ${activeTab === 'text' ? 'bg-background shadow-sm text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                  onClick={() => setActiveTab('text')}
                  disabled={status === 'loading'}
                >
                  Plain Text
                </button>
                <button
                  className={`flex-1 py-2 text-sm font-medium rounded-md transition-all ${activeTab === 'file' ? 'bg-background shadow-sm text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                  onClick={() => setActiveTab('file')}
                  disabled={status === 'loading'}
                >
                  File Upload
                </button>
              </div>

              {status === 'error' && (
                <div className="mb-4 flex items-center gap-2 rounded-lg bg-red-950/50 p-3 text-sm text-red-200 border border-red-900/50 shrink-0">
                  <AlertCircle size={16} className="shrink-0" />
                  <p>{errorMsg}</p>
                </div>
              )}

              {activeTab === 'text' ? (
                <form onSubmit={handleSubmitText} className="flex flex-col gap-5 flex-1">
                  <div className="space-y-1.5 shrink-0">
                    <label className="text-sm font-medium text-foreground">Source Name (Optional)</label>
                    <input
                      type="text"
                      placeholder="e.g. employee_handbook.md"
                      value={sourceName}
                      onChange={(e) => setSourceName(e.target.value)}
                      className="w-full rounded-lg border border-border bg-input px-4 py-2.5 focus:outline-none focus:ring-1 focus:ring-primary/50 transition-all"
                      disabled={status === 'loading'}
                    />
                  </div>

                  <div className="space-y-1.5 flex-1 flex flex-col min-h-[200px]">
                    <label className="text-sm font-medium text-foreground">Document Content *</label>
                    <textarea
                      placeholder="Paste the raw text content here..."
                      value={content}
                      onChange={(e) => setContent(e.target.value)}
                      className="w-full flex-1 rounded-lg border border-border bg-input px-4 py-3 font-mono text-sm focus:outline-none focus:ring-1 focus:ring-primary/50 transition-all resize-none"
                      required
                      disabled={status === 'loading'}
                    />
                  </div>

                  <div className="flex justify-end pt-2 shrink-0">
                    <button
                      type="submit"
                      disabled={!content.trim() || status === 'loading'}
                      className="flex items-center gap-2 rounded-lg bg-primary text-primary-foreground px-6 py-2.5 font-medium hover:bg-primary/90 transition-colors disabled:opacity-50"
                    >
                      {status === 'loading' ? (
                        <>
                          <Loader2 size={18} className="animate-spin" />
                          Processing...
                        </>
                      ) : (
                        <>
                          <FileText size={18} />
                          Ingest Text
                        </>
                      )}
                    </button>
                  </div>
                </form>
              ) : (
                <form onSubmit={handleSubmitFile} className="flex flex-col gap-5 flex-1">
                  <div className="flex-1 flex flex-col space-y-1.5 min-h-[200px]">
                    <label className="text-sm font-medium text-foreground">Upload Document *</label>
                    <div
                      className={`flex-1 flex flex-col items-center justify-center rounded-lg border-2 border-dashed transition-all ${
                        isDragging ? 'border-primary bg-primary/10' : 'border-border bg-input hover:border-primary/50 hover:bg-input/80'
                      }`}
                      onDragOver={handleDragOver}
                      onDragLeave={handleDragLeave}
                      onDrop={handleDrop}
                      onClick={() => fileInputRef.current?.click()}
                    >
                      <input
                        type="file"
                        ref={fileInputRef}
                        onChange={handleFileChange}
                        className="hidden"
                        accept=".pdf,.docx,.xlsx,.xls,.csv,.txt,.md,.log"
                        disabled={status === 'loading'}
                      />
                      {file ? (
                        <div className="flex flex-col items-center gap-2 text-center p-4">
                          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary/20 text-primary">
                            <FileText size={24} />
                          </div>
                          <p className="font-medium text-foreground">{file.name}</p>
                          <p className="text-xs text-muted-foreground">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation()
                              setFile(null)
                            }}
                            className="mt-2 text-sm text-red-400 hover:text-red-300 transition-colors"
                            disabled={status === 'loading'}
                          >
                            Remove file
                          </button>
                        </div>
                      ) : (
                        <div className="flex flex-col items-center gap-2 text-center p-4 cursor-pointer">
                          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-secondary text-muted-foreground">
                            <FileUp size={24} />
                          </div>
                          <p className="font-medium text-foreground">Click to upload or drag and drop</p>
                          <p className="text-xs text-muted-foreground">PDF, DOCX, XLSX, CSV, TXT, MD, LOG (Max 50MB)</p>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex justify-end pt-2 shrink-0">
                    <button
                      type="submit"
                      disabled={!file || status === 'loading'}
                      className="flex items-center gap-2 rounded-lg bg-primary text-primary-foreground px-6 py-2.5 font-medium hover:bg-primary/90 transition-colors disabled:opacity-50"
                    >
                      {status === 'loading' ? (
                        <>
                          <Loader2 size={18} className="animate-spin" />
                          Processing...
                        </>
                      ) : (
                        <>
                          <Upload size={18} />
                          Ingest File
                        </>
                      )}
                    </button>
                  </div>
                </form>
              )}
            </div>
          )}
        </div>
      </motion.div>
    </div>
  )
}

export default IngestModal
