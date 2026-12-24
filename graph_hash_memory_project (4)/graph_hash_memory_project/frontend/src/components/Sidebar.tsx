import { useState, useEffect } from 'react'
import { useStore } from '../store/useStore'

export function Sidebar() {
    const [isModalOpen, setIsModalOpen] = useState(false)
    const [formData, setFormData] = useState({ cid: '', text: '' })
    const [formStatus, setFormStatus] = useState<'idle' | 'saving' | 'success' | 'error'>('idle')
    const [graphStats, setGraphStats] = useState<any>(null)

    const { searchHistory, performSearch, activeView, setActiveView, graphData } = useStore()

    // Fetch graph stats for Analytics view
    useEffect(() => {
        if (activeView === 'analytics') {
            fetch('/stats')
                .then(res => res.json())
                .then(setGraphStats)
                .catch(() => { })
        }
    }, [activeView])

    const handleAddNode = async (e: React.FormEvent) => {
        e.preventDefault()
        if (!formData.cid.trim() || !formData.text.trim()) return
        setFormStatus('saving')
        try {
            const res = await fetch('/nodes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData)
            })
            if (res.ok) {
                setFormStatus('success')
                setFormData({ cid: '', text: '' })
                setTimeout(() => {
                    setIsModalOpen(false)
                    setFormStatus('idle')
                    window.location.reload()
                }, 800)
            } else {
                setFormStatus('error')
            }
        } catch {
            setFormStatus('error')
        }
    }

    const handleExport = async () => {
        try {
            const res = await fetch('/export')
            const data = await res.json()
            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
            const url = URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = 'mindgraph-export.json'
            a.click()
            URL.revokeObjectURL(url)
        } catch {
            console.error('Export failed')
        }
    }

    const handleImport = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (!file) return
        const reader = new FileReader()
        reader.onload = async (ev) => {
            try {
                const data = JSON.parse(ev.target?.result as string)
                await fetch('/import', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                })
                window.location.reload()
            } catch {
                console.error('Import failed')
            }
        }
        reader.readAsText(file)
    }

    const handleRecentSearch = (query: string) => {
        performSearch(query)
    }

    const defaultSuggestions = ['Graph theory', 'Hash collisions', 'Semantic search', 'Neural networks']
    const displaySearches = searchHistory.length > 0 ? searchHistory.slice(0, 6) : defaultSuggestions

    return (
        <aside className="h-full glass border-r border-white/5 flex flex-col overflow-hidden">
            {/* ── Navigation ── */}
            <div className="px-4 pt-5 pb-3">
                <span className="text-[10px] font-bold uppercase tracking-widest text-surface-200/25 font-mono">
                    Navigation
                </span>
            </div>
            <nav className="px-3 flex flex-col gap-0.5">
                <button
                    onClick={() => setActiveView('graph')}
                    className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-all duration-200 ${activeView === 'graph'
                            ? 'bg-brand-600/10 border border-brand-500/15 text-brand-400'
                            : 'text-surface-200/40 hover:text-surface-200/70 hover:bg-white/3 border border-transparent'
                        }`}
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="3" /><path d="M12 2v4m0 12v4M2 12h4m12 0h4" /></svg>
                    Knowledge Graph
                </button>
                <button
                    onClick={() => setActiveView('analytics')}
                    className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium transition-all duration-200 ${activeView === 'analytics'
                            ? 'bg-brand-600/10 border border-brand-500/15 text-brand-400'
                            : 'text-surface-200/40 hover:text-surface-200/70 hover:bg-white/3 border border-transparent'
                        }`}
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 3v18h18" /><path d="m18 9-5 5-4-4-6 6" /></svg>
                    Analytics
                </button>
            </nav>

            {/* ── Analytics View ── */}
            {activeView === 'analytics' && (
                <div className="px-4 pt-5 flex flex-col gap-3 animate-fadeIn">
                    <span className="text-[10px] font-bold uppercase tracking-widest text-surface-200/25 font-mono">
                        Graph Stats
                    </span>
                    <div className="glass-light rounded-xl p-3 flex flex-col gap-2">
                        <div className="flex justify-between text-xs">
                            <span className="text-surface-200/40">Total Nodes</span>
                            <span className="text-brand-400 font-bold font-mono">{graphData.nodes.length}</span>
                        </div>
                        <div className="flex justify-between text-xs">
                            <span className="text-surface-200/40">Total Edges</span>
                            <span className="text-accent-cyan font-bold font-mono">{graphData.links.length}</span>
                        </div>
                        {graphStats && (
                            <>
                                <div className="w-full h-px bg-white/5 my-1" />
                                <div className="flex justify-between text-xs">
                                    <span className="text-surface-200/40">Cache Hits</span>
                                    <span className="text-accent-emerald font-bold font-mono">{graphStats.hits}</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-surface-200/40">Cache Misses</span>
                                    <span className="text-accent-rose font-bold font-mono">{graphStats.misses}</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-surface-200/40">Hit Rate</span>
                                    <span className="text-accent-amber font-bold font-mono">{graphStats.hit_rate?.toFixed(1)}%</span>
                                </div>
                                <div className="flex justify-between text-xs">
                                    <span className="text-surface-200/40">Total Queries</span>
                                    <span className="text-white font-bold font-mono">{graphStats.total_queries}</span>
                                </div>
                            </>
                        )}
                    </div>
                </div>
            )}

            {/* ── Recent / Suggested Searches ── */}
            <div className="px-4 pt-5 pb-2">
                <span className="text-[10px] font-bold uppercase tracking-widest text-surface-200/25 font-mono">
                    {searchHistory.length > 0 ? 'Recent Searches' : 'Try Searching'}
                </span>
            </div>
            <div className="px-3 flex flex-col gap-0.5 flex-1 overflow-y-auto">
                {displaySearches.map((q, i) => (
                    <button
                        key={`${q}-${i}`}
                        onClick={() => handleRecentSearch(q)}
                        className="flex items-center gap-2 px-3 py-1.5 text-xs text-surface-200/40 hover:text-brand-400 hover:bg-brand-600/5 rounded-lg transition-all duration-200 text-left group"
                    >
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="shrink-0 group-hover:text-brand-400 transition-colors">
                            <circle cx="12" cy="12" r="10" /><polyline points="12,6 12,12 16,14" />
                        </svg>
                        <span className="truncate">{q}</span>
                    </button>
                ))}
            </div>

            {/* ── Bottom Actions ── */}
            <div className="p-3 flex flex-col gap-2 border-t border-white/5">
                <div className="flex gap-1.5">
                    <button
                        onClick={handleExport}
                        className="flex-1 flex items-center justify-center gap-1.5 py-2 text-[10px] font-semibold text-surface-200/40 hover:text-accent-cyan bg-white/3 hover:bg-white/5 rounded-lg transition-all duration-200 active:scale-95"
                    >
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3" /></svg>
                        Export
                    </button>
                    <label className="flex-1 flex items-center justify-center gap-1.5 py-2 text-[10px] font-semibold text-surface-200/40 hover:text-accent-cyan bg-white/3 hover:bg-white/5 rounded-lg transition-all duration-200 cursor-pointer active:scale-95">
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12" /></svg>
                        Import
                        <input type="file" className="hidden" onChange={handleImport} accept=".json" />
                    </label>
                </div>
                <button
                    onClick={() => setIsModalOpen(true)}
                    className="w-full flex items-center justify-center gap-2 py-2.5 bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold rounded-lg transition-all active:scale-[0.97] shadow-lg shadow-brand-600/20"
                >
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M12 5v14M5 12h14" /></svg>
                    Add Knowledge
                </button>
            </div>

            {/* ── Modal ── */}
            {isModalOpen && (
                <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50" onClick={() => { setIsModalOpen(false); setFormStatus('idle') }}>
                    <div className="glass rounded-2xl w-96 p-6 shadow-2xl glow-brand animate-fadeIn" onClick={e => e.stopPropagation()}>
                        <h2 className="text-base font-bold text-white mb-1">Add Knowledge Node</h2>
                        <p className="text-xs text-surface-200/40 mb-5">Add a new concept to the knowledge graph</p>
                        <form onSubmit={handleAddNode} className="flex flex-col gap-3">
                            <div>
                                <label className="text-[10px] font-semibold text-surface-200/40 uppercase tracking-wider mb-1 block">Node ID</label>
                                <input
                                    placeholder="e.g., n10"
                                    className="w-full px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 transition-colors font-mono"
                                    value={formData.cid}
                                    onChange={e => setFormData({ ...formData, cid: e.target.value })}
                                    required
                                />
                            </div>
                            <div>
                                <label className="text-[10px] font-semibold text-surface-200/40 uppercase tracking-wider mb-1 block">Content</label>
                                <textarea
                                    placeholder="Knowledge content..."
                                    className="w-full px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 transition-colors resize-none"
                                    rows={3}
                                    value={formData.text}
                                    onChange={e => setFormData({ ...formData, text: e.target.value })}
                                    required
                                />
                            </div>

                            {/* Status feedback */}
                            {formStatus === 'success' && (
                                <div className="flex items-center gap-2 text-xs text-accent-emerald bg-accent-emerald/10 px-3 py-2 rounded-lg">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 6L9 17l-5-5" /></svg>
                                    Node added successfully!
                                </div>
                            )}
                            {formStatus === 'error' && (
                                <div className="flex items-center gap-2 text-xs text-accent-rose bg-accent-rose/10 px-3 py-2 rounded-lg">
                                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" /><path d="M15 9l-6 6M9 9l6 6" /></svg>
                                    Failed to add node. Try again.
                                </div>
                            )}

                            <div className="flex justify-end gap-2 mt-2">
                                <button type="button" onClick={() => { setIsModalOpen(false); setFormStatus('idle') }} className="px-4 py-2 text-xs text-surface-200/50 hover:text-white transition-colors">
                                    Cancel
                                </button>
                                <button
                                    type="submit"
                                    disabled={formStatus === 'saving'}
                                    className="px-5 py-2 bg-brand-600 hover:bg-brand-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg transition-all active:scale-95 shadow-lg shadow-brand-600/20 flex items-center gap-2"
                                >
                                    {formStatus === 'saving' ? (
                                        <>
                                            <div className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                            Saving...
                                        </>
                                    ) : 'Save Node'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </aside>
    )
}
