import React from 'react'
import { Activity, Clock, Flame, ShieldAlert, BookOpen } from 'lucide-react'
import { motion } from 'framer-motion'

const StatItem = ({ label, value, icon: Icon, colorClass }) => (
  <div className="flex items-center gap-3 bg-secondary/20 p-3 rounded-lg border border-border">
    <div className={`p-2 rounded-md ${colorClass}`}>
      <Icon size={16} />
    </div>
    <div className="flex flex-col">
      <span className="text-xs text-muted-foreground">{label}</span>
      <span className="text-sm font-mono font-medium">{value}</span>
    </div>
  </div>
)

const RagTelemetry = ({ currentChunks, layout = 'sidebar' }) => {
  const hasChunks = currentChunks && currentChunks.length > 0
  
  const avgDecay = hasChunks ? currentChunks.reduce((acc, c) => acc + (c.decay_score || 0), 0) / currentChunks.length : 0
  const avgFreshness = hasChunks ? currentChunks.reduce((acc, c) => acc + (c.freshness_score || 0), 0) / currentChunks.length : 0
  const avgPopularity = hasChunks ? currentChunks.reduce((acc, c) => acc + (c.popularity_score || 0), 0) / currentChunks.length : 0

  if (layout === 'statusbar') {
    return (
      <motion.div 
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-4 bg-background border-t border-border p-2 px-6 shrink-0 overflow-x-auto text-xs"
      >
        <div className="flex items-center gap-1.5 text-muted-foreground font-mono mr-4 whitespace-nowrap">
          <Activity size={14} className={hasChunks ? "text-green-400" : "text-muted-foreground"} /> CONTEXT_TELEMETRY
        </div>
        {hasChunks ? (
          <div className="flex items-center gap-6 whitespace-nowrap">
            <span className="flex items-center gap-1.5"><BookOpen size={14} className="text-primary"/> Chunks: {currentChunks.length}</span>
            <span className="flex items-center gap-1.5"><ShieldAlert size={14} className="text-red-400"/> Avg Decay: {avgDecay.toFixed(3)}</span>
            <span className="flex items-center gap-1.5"><Clock size={14} className="text-blue-400"/> Avg Fresh: {avgFreshness.toFixed(3)}</span>
            <span className="flex items-center gap-1.5"><Flame size={14} className="text-orange-400"/> Avg Pop: {avgPopularity.toFixed(3)}</span>
          </div>
        ) : (
          <div className="text-muted-foreground italic">Awaiting query...</div>
        )}
      </motion.div>
    )
  }

  // Sidebar Layout
  return (
    <motion.div 
      initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }}
      className="w-72 bg-background border-l border-border flex flex-col shrink-0"
    >
      <div className="h-14 border-b border-border flex items-center px-4 gap-2 bg-secondary/10">
        <Activity size={16} className={hasChunks ? "text-green-500" : "text-muted-foreground"} />
        <h3 className="font-semibold text-sm">Telemetry</h3>
      </div>
      
      <div className="p-4 flex flex-col gap-4 overflow-y-auto">
        <div className="text-xs text-muted-foreground mb-1 uppercase tracking-wider font-semibold">Current Context</div>
        {hasChunks ? (
          <>
            <StatItem label="Retrieved Chunks" value={currentChunks.length} icon={BookOpen} colorClass="bg-primary/10 text-primary" />
            <StatItem label="Avg Decay Score" value={avgDecay.toFixed(3)} icon={ShieldAlert} colorClass="bg-red-500/10 text-red-400" />
            <StatItem label="Avg Freshness" value={avgFreshness.toFixed(3)} icon={Clock} colorClass="bg-blue-500/10 text-blue-400" />
            <StatItem label="Avg Popularity" value={avgPopularity.toFixed(3)} icon={Flame} colorClass="bg-orange-500/10 text-orange-400" />
            
            <div className="mt-4 p-3 rounded-lg bg-blue-500/5 border border-blue-500/20 text-xs text-blue-200">
              <p>These metrics show how the Forgetful RAG time-decay algorithm dynamically ranked the current context window.</p>
            </div>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center p-6 text-center gap-2 border border-dashed border-border rounded-lg mt-4">
            <Activity size={24} className="text-muted-foreground/50" />
            <p className="text-xs text-muted-foreground">Ask a question to see RAG telemetry.</p>
          </div>
        )}
      </div>
    </motion.div>
  )
}

export default RagTelemetry
