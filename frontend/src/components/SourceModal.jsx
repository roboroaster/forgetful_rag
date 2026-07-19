import React from 'react'
import { motion } from 'framer-motion'
import { X, Clock, Flame, ShieldAlert, Zap } from 'lucide-react'

const ScoreBadge = ({ label, score, icon: Icon, colorClass }) => {
  // Score is typically 0.0 to 1.0 (or higher for decay if scaled).
  const percentage = Math.min(Math.max((score || 0) * 100, 0), 100)
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center justify-between text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5"><Icon size={12} /> {label}</span>
        <span className="font-mono">{score?.toFixed(3)}</span>
      </div>
      <div className="h-1.5 w-full bg-secondary overflow-hidden rounded-full">
        <div className={`h-full ${colorClass}`} style={{ width: `${percentage}%` }} />
      </div>
    </div>
  )
}

const SourceModal = ({ chunks, onClose }) => {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4">
      <motion.div 
        initial={{ opacity: 0, scale: 0.95, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 20 }}
        className="w-full max-w-4xl overflow-hidden rounded-2xl border border-border bg-background shadow-2xl flex flex-col max-h-[90vh]"
      >
        <div className="flex items-center justify-between border-b border-border p-4 bg-secondary/30 shrink-0">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary/20 text-primary border border-primary/20">
              <Zap size={18} />
            </div>
            <h2 className="text-lg font-semibold">Context Sources ({chunks.length})</h2>
          </div>
          <button onClick={onClose} className="rounded-md p-1.5 hover:bg-secondary text-muted-foreground hover:text-foreground transition-colors">
            <X size={20} />
          </button>
        </div>

        <div className="overflow-y-auto p-6 bg-background/50">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {chunks.map((chunk, i) => (
              <div key={i} className="flex flex-col border border-border bg-card rounded-xl overflow-hidden shadow-sm">
                <div className="p-3 border-b border-border bg-secondary/20 flex justify-between items-center">
                  <span className="text-sm font-semibold text-primary">Chunk {i + 1}</span>
                  <span className="text-xs font-mono text-muted-foreground bg-secondary px-2 py-0.5 rounded-md border border-border">{chunk.source || chunk.chunk_id?.substring(0, 8)}</span>
                </div>
                
                <div className="p-4 flex-1">
                  <p className="text-sm text-foreground/80 font-mono whitespace-pre-wrap overflow-y-auto max-h-[150px] custom-scrollbar">
                    {chunk.content_preview || chunk.content || 'No content preview available.'}
                  </p>
                </div>

                <div className="p-4 bg-secondary/10 border-t border-border grid grid-cols-1 gap-3">
                  <ScoreBadge label="Decay Score" score={chunk.decay_score} icon={ShieldAlert} colorClass="bg-red-500" />
                  <div className="grid grid-cols-2 gap-4">
                    <ScoreBadge label="Freshness" score={chunk.freshness_score} icon={Clock} colorClass="bg-blue-500" />
                    <ScoreBadge label="Popularity" score={chunk.popularity_score} icon={Flame} colorClass="bg-orange-500" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </motion.div>
    </div>
  )
}

export default SourceModal
