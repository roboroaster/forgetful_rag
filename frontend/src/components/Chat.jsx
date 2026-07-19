import React, { useState, useRef, useEffect } from 'react'
import { Send, Loader2, Zap, BrainCircuit, Clock, ChevronRight } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import { motion, AnimatePresence } from 'framer-motion'
import { queryKnowledgeBase } from '../api'
import SourceModal from './SourceModal'

const formatContent = (content) => {
  if (!content) return ''
  // Matches [Source: filename.md] or [Source: 2] or [Source: file.md | Relevance: 0.5]
  return content.replace(/\[Source:?\s*([^\]]+)\]/gi, (match, p1) => {
    // Keep just the filename or number, dropping the extra metadata like relevance
    const cleanName = p1.split('|')[0].trim()
    return `[${cleanName}](#source)`
  })
}

const Chat = ({ onContextUpdate }) => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I am your Forgetful RAG assistant. Ask me anything about your knowledge base.',
      id: 'init'
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [selectedChunks, setSelectedChunks] = useState(null)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || loading) return

    const userMessage = { role: 'user', content: input, id: Date.now().toString() }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const data = await queryKnowledgeBase(userMessage.content)
      const aiMessage = { 
        role: 'assistant', 
        content: data.answer, 
        id: (Date.now() + 1).toString(),
        metadata: data
      }
      setMessages(prev => [...prev, aiMessage])
      if (onContextUpdate && data.sources) {
        onContextUpdate(data.sources)
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `**Error:** Failed to fetch response. ${err.message}`,
        id: (Date.now() + 1).toString(),
        isError: true
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-full flex-col w-full relative">
      <div className="flex-1 overflow-y-auto scroll-smooth">
        <div className="flex flex-col gap-6 pb-20 p-6 max-w-4xl mx-auto w-full">
          {messages.map((msg) => (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              key={msg.id}
              className={`flex gap-4 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {msg.role === 'assistant' && (
                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary border border-border">
                  <BrainCircuit size={18} />
                </div>
              )}
              
              <div className={`max-w-[85%] rounded-2xl px-5 py-3.5 ${
                msg.role === 'user' 
                  ? 'bg-primary text-primary-foreground' 
                  : msg.isError 
                    ? 'bg-red-950/50 border border-red-900 text-red-200'
                    : 'bg-secondary/50 border border-border'
              }`}>
                <div className={msg.role === 'assistant' ? 'prose prose-invert max-w-none' : 'whitespace-pre-wrap'}>
                  {msg.role === 'assistant' ? (
                    <ReactMarkdown
                      components={{
                        a: ({node, ...props}) => {
                          if (props.href === '#source') {
                            const sourceText = String(props.children)
                            let tooltipText = sourceText

                            // If it's just a number, try to cross-reference the source filename from metadata
                            if (!isNaN(sourceText) && msg.metadata && msg.metadata.sources) {
                              // LLMs typically use 1-based indexing for sources
                              const index = parseInt(sourceText, 10) - 1
                              const sourceObj = msg.metadata.sources[index]
                              if (sourceObj && sourceObj.source) {
                                tooltipText = `Source File: ${sourceObj.source}`
                              }
                            }

                            const hasTooltip = tooltipText !== sourceText

                            return (
                              <span 
                                title={hasTooltip ? tooltipText : undefined}
                                className={`inline-flex items-center bg-secondary/40 text-muted-foreground hover:text-foreground hover:bg-secondary/80 px-1.5 py-0.5 rounded-md text-[11px] font-mono mx-1 border border-border/50 align-middle shadow-sm transition-colors ${hasTooltip ? 'cursor-help' : 'cursor-default'}`}
                              >
                                {props.children}
                              </span>
                            )
                          }
                          return <a {...props} className="text-blue-400 hover:underline" />
                        }
                      }}
                    >
                      {formatContent(msg.content)}
                    </ReactMarkdown>
                  ) : (
                    msg.content
                  )}
                </div>
                
                {msg.metadata && msg.metadata.sources && (
                  <div className="mt-4 flex flex-wrap gap-2 pt-3 border-t border-border/50">
                    <button 
                      onClick={() => setSelectedChunks(msg.metadata.sources)}
                      className="flex items-center gap-1.5 text-xs text-primary bg-primary/10 hover:bg-primary/20 transition-colors px-3 py-1.5 rounded-md border border-primary/20 font-medium"
                    >
                      <Zap size={14} />
                      View {msg.metadata.sources.length} Sources <ChevronRight size={14} />
                    </button>
                  </div>
                )}
              </div>
            </motion.div>
          ))}
          {loading && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-4">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary border border-border">
                <BrainCircuit size={18} />
              </div>
              <div className="flex items-center bg-secondary/50 border border-border rounded-2xl px-5 py-3.5 h-[52px]">
                <Loader2 className="animate-spin text-muted-foreground" size={20} />
              </div>
            </motion.div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="p-4 bg-background/80 backdrop-blur-sm border-t border-border/50 shrink-0">
        <form onSubmit={handleSubmit} className="relative flex items-center max-w-4xl mx-auto w-full">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask anything..."
            className="w-full rounded-full border border-border bg-input/50 px-6 py-4 pr-14 focus:outline-none focus:ring-1 focus:ring-primary/50 transition-all placeholder:text-muted-foreground"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="absolute right-2 flex h-10 w-10 items-center justify-center rounded-full bg-primary text-primary-foreground transition-all hover:scale-105 disabled:opacity-50 disabled:hover:scale-100"
          >
            <Send size={18} className={input.trim() && !loading ? 'translate-x-[-1px] translate-y-[1px]' : ''} />
          </button>
        </form>
      </div>

      <AnimatePresence>
        {selectedChunks && <SourceModal chunks={selectedChunks} onClose={() => setSelectedChunks(null)} />}
      </AnimatePresence>
    </div>
  )
}

export default Chat
