import React, { useState, useRef, useEffect } from 'react'
import { X, Upload, FileText, CheckCircle2, AlertCircle, Loader2, FileUp, Trash2, Database, DownloadCloud } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { ingestDocument, ingestFile, getDocuments, toggleDocument, deleteDocument, downloadDocument } from '../api'

const DeleteButton = ({ status, onDelete, onCancel }) => {
  const [countdown, setCountdown] = useState(3)

  useEffect(() => {
    if (countdown > 0 && status === 'confirming') {
      const timer = setTimeout(() => setCountdown(countdown - 1), 1000)
      return () => clearTimeout(timer)
    }
  }, [countdown, status])

  if (status === 'success') {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        className="flex justify-end items-center text-green-500 gap-1 pr-2"
      >
        <CheckCircle2 size={18} />
        <span className="text-xs font-medium">Deleted</span>
      </motion.div>
    )
  }

  return (
    <motion.div 
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 20 }}
      transition={{ duration: 0.15 }}
      className="flex items-center justify-end gap-2"
    >
      <button 
        onClick={onCancel}
        disabled={status === 'deleting'}
        className="text-xs px-2 py-1 rounded bg-secondary text-foreground hover:bg-secondary/80 transition-colors disabled:opacity-50"
      >
        Cancel
      </button>
      <button 
        onClick={onDelete}
        disabled={countdown > 0 || status === 'deleting'}
        className={`text-xs px-2 py-1 rounded transition-colors flex items-center gap-1 ${countdown > 0 ? 'bg-red-950 text-red-500/50 cursor-not-allowed' : 'bg-red-600 text-white hover:bg-red-500'} disabled:opacity-50`}
      >
        {status === 'deleting' ? <Loader2 size={12} className="animate-spin" /> : null}
        {countdown > 0 ? `Confirm (${countdown})` : 'Confirm'}
      </button>
    </motion.div>
  )
}

const IngestModal = ({ onClose }) => {
  const [activeTab, setActiveTab] = useState('text') // 'text', 'file', 'manage'
  const [sourceName, setSourceName] = useState('')
  const [content, setContent] = useState('')
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('idle') // idle, loading, success, error
  const [result, setResult] = useState(null)
  const [errorMsg, setErrorMsg] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  // Manage documents state
  const [documents, setDocuments] = useState([])
  const [docsLoading, setDocsLoading] = useState(false)
  const [deleteState, setDeleteState] = useState({ id: null, status: 'idle' }) // idle, confirming, deleting, success
  const [downloadingDocId, setDownloadingDocId] = useState(null)
  const [notification, setNotification] = useState(null)
  
  const downloadClicksRef = useRef([])
  const [rateLimitCountdown, setRateLimitCountdown] = useState(0)

  const showNotification = (type, message) => {
    setNotification({ type, message })
    setTimeout(() => {
      setNotification(null)
    }, 4000)
  }

  useEffect(() => {
    if (activeTab === 'manage') {
      fetchDocuments()
    }
  }, [activeTab])

  useEffect(() => {
    if (rateLimitCountdown > 0) {
      const timer = setTimeout(() => {
        setRateLimitCountdown(prev => prev - 1)
        if (rateLimitCountdown === 1) {
          downloadClicksRef.current = []
        }
      }, 1000)
      return () => clearTimeout(timer)
    }
  }, [rateLimitCountdown])

  const fetchDocuments = async () => {
    setDocsLoading(true)
    try {
      const docs = await getDocuments()
      setDocuments(docs)
    } catch (err) {
      console.error(err)
    } finally {
      setDocsLoading(false)
    }
  }

  const handleToggle = async (docId, currentStatus) => {
    try {
      setDocuments(docs => docs.map(d => d.doc_id === docId ? { ...d, is_enabled: !currentStatus } : d))
      await toggleDocument(docId, !currentStatus)
    } catch (err) {
      // Revert on error
      setDocuments(docs => docs.map(d => d.doc_id === docId ? { ...d, is_enabled: currentStatus } : d))
      console.error(err)
    }
  }

  const handleDelete = async (docId) => {
    setDeleteState({ id: docId, status: 'deleting' })
    try {
      await deleteDocument(docId)
      setDeleteState({ id: docId, status: 'success' })
      setTimeout(() => {
        setDocuments(docs => docs.filter(d => d.doc_id !== docId))
        setDeleteState({ id: null, status: 'idle' })
      }, 1500)
    } catch (err) {
      console.error(err)
      setDeleteState({ id: null, status: 'idle' })
      showNotification('error', err.message || 'Failed to delete document')
    }
  }

  const handleDownload = async (docId, source) => {
    if (rateLimitCountdown > 0) return;

    const now = Date.now();
    // Clean up clicks older than 2 seconds
    downloadClicksRef.current = downloadClicksRef.current.filter(t => now - t < 2000);
    
    // If they clicked 3 times or more in the last 2 seconds, trigger rate limit
    if (downloadClicksRef.current.length >= 3) {
      setRateLimitCountdown(5);
      showNotification('error', 'Downloading too fast! Please slow down.');
      return;
    }
    
    downloadClicksRef.current.push(now);
    setDownloadingDocId(docId)
    try {
      await downloadDocument(docId, source)
      showNotification('success', 'File downloaded successfully.')
    } catch (err) {
      console.error(err)
      showNotification('error', err.message || 'Failed to download document')
    } finally {
      setDownloadingDocId(null)
    }
  }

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

  const formatSize = (bytes) => {
    if (bytes === 0 || !bytes) return 'N/A'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const tabVariants = {
    initial: { opacity: 0, y: 10, scale: 0.98 },
    animate: { opacity: 1, y: 0, scale: 1, transition: { duration: 0.2, ease: "easeOut" } },
    exit: { opacity: 0, y: -10, scale: 0.98, transition: { duration: 0.15, ease: "easeIn" } }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 20 }}
        className="w-full max-w-3xl overflow-hidden rounded-2xl border border-border bg-background shadow-2xl flex flex-col max-h-[90vh]"
      >
        <div className="flex items-center justify-between border-b border-border p-4 bg-secondary/30 shrink-0">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md bg-secondary border border-border">
              <Database size={18} />
            </div>
            <h2 className="text-lg font-semibold">Knowledge Base Settings</h2>
          </div>
          <button onClick={onClose} className="rounded-md p-1.5 hover:bg-secondary text-muted-foreground hover:text-foreground transition-colors">
            <X size={20} />
          </button>
        </div>

        <div className="overflow-y-auto p-6 flex-1 flex flex-col relative">
          <AnimatePresence>
            {notification && (
              <motion.div
                initial={{ opacity: 0, y: -20, x: '-50%' }}
                animate={{ opacity: 1, y: 0, x: '-50%' }}
                exit={{ opacity: 0, y: -20, x: '-50%' }}
                className={`absolute top-4 left-1/2 z-50 flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm shadow-xl border min-w-[300px] max-w-[90%] ${
                  notification.type === 'error' 
                    ? 'bg-red-950 text-red-200 border-red-900/50' 
                    : 'bg-green-950 text-green-200 border-green-900/50'
                }`}
              >
                {notification.type === 'error' ? <AlertCircle size={16} className="shrink-0" /> : <CheckCircle2 size={16} className="shrink-0" />}
                <p className="font-medium flex-1">{notification.message}</p>
                <button onClick={() => setNotification(null)} className="ml-2 hover:opacity-100 text-current opacity-60 transition-opacity">
                  <X size={14} />
                </button>
              </motion.div>
            )}
          </AnimatePresence>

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
              <div className="flex bg-secondary/50 p-1 rounded-lg mb-6 shrink-0 relative overflow-hidden">
                <button
                  className={`flex-1 py-2 text-sm font-medium rounded-md transition-all relative z-10 ${activeTab === 'text' ? 'text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                  onClick={() => setActiveTab('text')}
                  disabled={status === 'loading'}
                >
                  Plain Text
                </button>
                <button
                  className={`flex-1 py-2 text-sm font-medium rounded-md transition-all relative z-10 ${activeTab === 'file' ? 'text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                  onClick={() => setActiveTab('file')}
                  disabled={status === 'loading'}
                >
                  File Upload
                </button>
                <button
                  className={`flex-1 py-2 text-sm font-medium rounded-md transition-all relative z-10 ${activeTab === 'manage' ? 'text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                  onClick={() => setActiveTab('manage')}
                  disabled={status === 'loading'}
                >
                  Manage Documents
                </button>
                {/* Active Tab Indicator */}
                <div 
                  className="absolute top-1 bottom-1 w-[calc(33.33%-0.33rem)] bg-background shadow-sm rounded-md transition-all duration-300 ease-out z-0"
                  style={{
                    left: activeTab === 'text' ? '4px' : activeTab === 'file' ? 'calc(33.33% + 2px)' : 'calc(66.66%)'
                  }}
                />
              </div>

              {status === 'error' && (
                <div className="mb-4 flex items-center gap-2 rounded-lg bg-red-950/50 p-3 text-sm text-red-200 border border-red-900/50 shrink-0">
                  <AlertCircle size={16} className="shrink-0" />
                  <p>{errorMsg}</p>
                </div>
              )}

              <AnimatePresence mode="wait">
                {activeTab === 'manage' && (
                  <motion.div 
                    key="manage" 
                    variants={tabVariants}
                    initial="initial" animate="animate" exit="exit"
                    className="flex-1 flex flex-col overflow-hidden"
                  >
                    {docsLoading ? (
                      <div className="flex-1 flex items-center justify-center">
                        <Loader2 size={24} className="animate-spin text-muted-foreground" />
                      </div>
                    ) : (
                      <div className="border border-border rounded-lg overflow-hidden flex-1 flex flex-col">
                        <div className="overflow-y-auto flex-1">
                          <table className="w-full text-sm text-left relative">
                            <thead className="text-xs uppercase bg-secondary/50 sticky top-0 z-10">
                              <tr>
                                <th className="px-4 py-3">Document</th>
                                <th className="px-4 py-3">Format</th>
                                <th className="px-4 py-3">Size</th>
                                <th className="px-4 py-3 text-center">Status</th>
                                <th className="px-4 py-3 text-right">Actions</th>
                              </tr>
                            </thead>
                            <tbody>
                              <AnimatePresence>
                                {documents.length === 0 ? (
                                  <motion.tr initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                                    <td colSpan="5" className="text-center py-8 text-muted-foreground">
                                      No documents found in knowledge base.
                                    </td>
                                  </motion.tr>
                                ) : (
                                  documents.map((doc) => (
                                    <motion.tr 
                                      key={doc.doc_id} 
                                      initial={{ opacity: 0, y: 5 }}
                                      animate={{ opacity: 1, y: 0 }}
                                      exit={{ opacity: 0, x: -20, transition: { duration: 0.2 } }}
                                      className="border-b border-border hover:bg-secondary/20"
                                    >
                                      <td className="px-4 py-3 font-medium truncate max-w-[200px]" title={doc.source}>
                                        {doc.source}
                                      </td>
                                      <td className="px-4 py-3">
                                        <span className="bg-secondary px-2 py-1 rounded text-xs font-mono">{doc.format}</span>
                                      </td>
                                      <td className="px-4 py-3 text-muted-foreground">
                                        {formatSize(doc.file_size)}
                                      </td>
                                      <td className="px-4 py-3 text-center">
                                        <button 
                                          onClick={() => handleToggle(doc.doc_id, doc.is_enabled)}
                                          className={`relative inline-flex h-5 w-9 items-center rounded-full transition-colors focus:outline-none ${doc.is_enabled ? 'bg-green-500' : 'bg-muted'}`}
                                        >
                                          <span className={`inline-block h-3.5 w-3.5 transform rounded-full bg-white transition-transform ${doc.is_enabled ? 'translate-x-4' : 'translate-x-1'}`} />
                                        </button>
                                      </td>
                                      <td className="px-4 py-3 text-right overflow-hidden min-w-[140px]">
                                        <div className="flex justify-end items-center gap-1">
                                          <AnimatePresence mode="wait">
                                            {deleteState.id === doc.doc_id ? (
                                              <DeleteButton 
                                                key="confirm"
                                                status={deleteState.status}
                                                onCancel={() => setDeleteState({ id: null, status: 'idle' })}
                                                onDelete={() => handleDelete(doc.doc_id)} 
                                              />
                                            ) : (
                                              <motion.div 
                                                key="actions"
                                                initial={{ opacity: 0, x: -10 }}
                                                animate={{ opacity: 1, x: 0 }}
                                                exit={{ opacity: 0, x: -10 }}
                                                transition={{ duration: 0.15 }}
                                                className="flex items-center gap-1"
                                              >
                                                <button
                                                  onClick={() => handleDownload(doc.doc_id, doc.source)}
                                                  disabled={downloadingDocId === doc.doc_id || rateLimitCountdown > 0}
                                                  className={`text-muted-foreground hover:text-primary p-1.5 rounded hover:bg-primary/20 transition-colors disabled:opacity-50 ${rateLimitCountdown > 0 ? 'text-red-400 bg-red-950/20 cursor-not-allowed' : ''}`}
                                                  title={rateLimitCountdown > 0 ? `Cooldown: ${rateLimitCountdown}s` : "Download Document"}
                                                >
                                                  {rateLimitCountdown > 0 ? (
                                                    <span className="w-4 h-4 flex items-center justify-center font-mono text-[10px] font-bold">{rateLimitCountdown}</span>
                                                  ) : downloadingDocId === doc.doc_id ? (
                                                    <Loader2 size={16} className="animate-spin" />
                                                  ) : (
                                                    <DownloadCloud size={16} />
                                                  )}
                                                </button>
                                                <button 
                                                  onClick={() => setDeleteState({ id: doc.doc_id, status: 'confirming' })}
                                                  className="text-red-400 hover:text-red-300 p-1.5 rounded hover:bg-red-950/30 transition-colors"
                                                  title="Delete Document"
                                                >
                                                  <Trash2 size={16} />
                                                </button>
                                              </motion.div>
                                            )}
                                          </AnimatePresence>
                                        </div>
                                      </td>
                                    </motion.tr>
                                  ))
                                )}
                              </AnimatePresence>
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}
                  </motion.div>
                )}

                {activeTab === 'text' && (
                  <motion.form 
                    key="text" 
                    variants={tabVariants}
                    initial="initial" animate="animate" exit="exit"
                    onSubmit={handleSubmitText} 
                    className="flex flex-col gap-5 flex-1"
                  >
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
                  </motion.form>
                )}

                {activeTab === 'file' && (
                  <motion.form 
                    key="file" 
                    variants={tabVariants}
                    initial="initial" animate="animate" exit="exit"
                    onSubmit={handleSubmitFile} 
                    className="flex flex-col gap-5 flex-1"
                  >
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
                  </motion.form>
                )}
              </AnimatePresence>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  )
}

export default IngestModal
