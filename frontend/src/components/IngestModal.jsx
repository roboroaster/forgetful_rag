import React, { useState } from 'react'
import { X, Upload, FileText, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react'
import { motion } from 'framer-motion'
import { ingestDocument } from '../api'

const IngestModal = ({ onClose }) => {
  const [sourceName, setSourceName] = useState('')
  const [content, setContent] = useState('')
  const [status, setStatus] = useState('idle') // idle, loading, success, error
  const [result, setResult] = useState(null)
  const [errorMsg, setErrorMsg] = useState('')

  const handleSubmit = async (e) => {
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

        <div className="overflow-y-auto p-6">
          {status === 'success' && result ? (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center justify-center py-8 text-center">
              <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-500/20 text-green-400">
                <CheckCircle2 size={32} />
              </div>
              <h3 className="text-xl font-medium mb-2">Ingestion Complete</h3>
              <p className="text-muted-foreground mb-6">
                Successfully processed and vectorized into <strong>{result.total_chunks}</strong> chunks.
              </p>
              <button 
                onClick={() => setStatus('idle')}
                className="rounded-full bg-secondary px-6 py-2 text-sm font-medium hover:bg-secondary/80 transition-colors"
              >
                Ingest Another Document
              </button>
            </motion.div>
          ) : (
            <form onSubmit={handleSubmit} className="flex flex-col gap-5">
              <div className="space-y-1.5">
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

              <div className="space-y-1.5 flex-1 flex flex-col">
                <label className="text-sm font-medium text-foreground">Document Content *</label>
                <textarea
                  placeholder="Paste the raw text content here..."
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  className="w-full flex-1 rounded-lg border border-border bg-input px-4 py-3 min-h-[250px] font-mono text-sm focus:outline-none focus:ring-1 focus:ring-primary/50 transition-all resize-y"
                  required
                  disabled={status === 'loading'}
                />
              </div>

              {status === 'error' && (
                <div className="flex items-center gap-2 rounded-lg bg-red-950/50 p-3 text-sm text-red-200 border border-red-900/50">
                  <AlertCircle size={16} className="shrink-0" />
                  <p>{errorMsg}</p>
                </div>
              )}

              <div className="flex justify-end pt-2">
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
                      Ingest Document
                    </>
                  )}
                </button>
              </div>
            </form>
          )}
        </div>
      </motion.div>
    </div>
  )
}

export default IngestModal
