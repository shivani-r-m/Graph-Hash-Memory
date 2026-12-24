import { useStore } from '../store/useStore'
import { useState, useEffect } from 'react'

export function ResultsPanel() {
    const { results, isLoading, query } = useStore()
    const [reasoning, setReasoning] = useState<string | null>(null)
    const [isReasoning, setIsReasoning] = useState(false)

    useEffect(() => {
        if (results.length > 0 && query) {
            setIsReasoning(true)
            fetch('/reason', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query,
                    context_nodes: results.slice(0, 3).map((r: any) => r.text)
                })
            })
                .then(res => res.json())
                .then(data => setReasoning(data.reasoning))
                .catch(() => setReasoning("Unable to generate reasoning."))
                .finally(() => setIsReasoning(false))
        } else {
            setReasoning(null)
        }
    }, [results, query])

    return (
        <aside className="w-[360px] shrink-0 glass border-l border-white/5 flex flex-col overflow-hidden">
            {/* Panel Header */}
            <div className="px-5 py-4 border-b border-white/5 flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <div className="w-2 h-2 rounded-full bg-accent-emerald animate-pulse" />
                    <h2 className="text-sm font-semibold text-white tracking-tight">Results</h2>
                </div>
                {results.length > 0 && (
                    <span className="text-[10px] font-mono text-surface-200/50 bg-white/5 px-2 py-0.5 rounded-full">
                        {results.length} found
                    </span>
                )}
            </div>

            {/* Results Body */}
            <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-3">
                {/* Loading State */}
                {isLoading && (
                    <div className="flex flex-col items-center justify-center py-16 gap-3">
                        <div className="relative w-10 h-10">
                            <div className="absolute inset-0 rounded-full border-2 border-brand-500/20" />
                            <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-brand-500 animate-spin" />
                        </div>
                        <span className="text-xs text-surface-200/40 font-medium">Searching embeddings...</span>
                    </div>
                )}

                {/* Results List */}
                {!isLoading && results.map((res: any, i: number) => (
                    <div
                        key={res.cid}
                        className="group p-4 glass-light rounded-xl hover:bg-white/8 transition-all duration-300 cursor-pointer animate-fadeIn"
                        style={{ animationDelay: `${i * 80}ms` }}
                    >
                        <div className="flex justify-between items-center mb-2">
                            <div className="flex items-center gap-2">
                                <span className="text-[10px] font-mono text-brand-400/70 bg-brand-500/10 px-1.5 py-0.5 rounded">
                                    {res.cid}
                                </span>
                                {res.type && res.type !== 'concept' && (
                                    <span className={`text-[9px] px-1.5 py-0.5 rounded font-semibold uppercase tracking-wider ${res.type === 'education' ? 'bg-accent-amber/10 text-accent-amber' :
                                            res.type === 'healthcare' ? 'bg-accent-emerald/10 text-accent-emerald' :
                                                res.type === 'computer_science' ? 'bg-accent-cyan/10 text-accent-cyan' :
                                                    'bg-white/5 text-surface-200/30'
                                        }`}>
                                        {res.type === 'computer_science' ? 'CS' : res.type}
                                    </span>
                                )}
                            </div>
                            <span className="text-[10px] font-mono font-bold text-accent-cyan">
                                {(res.score * 100).toFixed(1)}%
                            </span>
                        </div>
                        <p className="text-[13px] text-surface-200/80 leading-relaxed group-hover:text-white transition-colors">
                            {res.text}
                        </p>
                        {/* Wikipedia Link + Score bar */}
                        <div className="mt-3 flex items-center justify-between gap-3">
                            <div className="flex-1 bg-white/5 rounded-full overflow-hidden">
                                <div
                                    className="score-bar"
                                    style={{ width: `${Math.min(res.score * 100, 100)}%` }}
                                />
                            </div>
                            {res.wiki_url && (
                                <a
                                    href={res.wiki_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center gap-1 text-[10px] font-semibold text-brand-400 hover:text-accent-cyan transition-colors shrink-0"
                                    onClick={(e) => e.stopPropagation()}
                                >
                                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                                        <path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6" />
                                        <polyline points="15,3 21,3 21,9" />
                                        <line x1="10" y1="14" x2="21" y2="3" />
                                    </svg>
                                    Wiki
                                </a>
                            )}
                        </div>
                    </div>
                ))}

                {/* Empty State */}
                {!isLoading && results.length === 0 && (
                    <div className="flex flex-col items-center justify-center py-20 gap-4">
                        <div className="w-16 h-16 rounded-2xl bg-white/3 border border-white/5 flex items-center justify-center">
                            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-surface-200/20">
                                <circle cx="11" cy="11" r="8" />
                                <path d="m21 21-4.35-4.35" />
                            </svg>
                        </div>
                        <div className="text-center">
                            <p className="text-sm font-medium text-surface-200/30">No results yet</p>
                            <p className="text-xs text-surface-200/15 mt-1">Search the knowledge graph above</p>
                        </div>
                    </div>
                )}
            </div>

            {/* AI Reasoning Panel */}
            {(reasoning || isReasoning) && results.length > 0 && (
                <div className="border-t border-white/5 p-4">
                    <div className="glass-light rounded-xl p-4">
                        <div className="flex items-center gap-2 mb-3">
                            <div className="w-5 h-5 rounded-md bg-gradient-to-br from-brand-500 to-accent-cyan flex items-center justify-center">
                                <svg width="10" height="10" viewBox="0 0 24 24" fill="white">
                                    <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
                                </svg>
                            </div>
                            <span className="text-xs font-semibold text-white">AI Reasoning</span>
                        </div>
                        {isReasoning ? (
                            <div className="flex items-center gap-1.5 py-2">
                                <div className="typing-dot w-1.5 h-1.5 rounded-full bg-brand-400" />
                                <div className="typing-dot w-1.5 h-1.5 rounded-full bg-brand-400" />
                                <div className="typing-dot w-1.5 h-1.5 rounded-full bg-brand-400" />
                            </div>
                        ) : (
                            <p className="text-xs text-surface-200/60 leading-relaxed">
                                {reasoning}
                            </p>
                        )}
                    </div>
                </div>
            )}
        </aside>
    )
}
