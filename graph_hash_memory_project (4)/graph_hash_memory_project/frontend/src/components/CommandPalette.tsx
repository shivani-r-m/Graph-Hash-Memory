import { useState, useEffect, useCallback } from 'react'
import { useStore } from '../store/useStore'

export function CommandPalette() {
    const [isOpen, setIsOpen] = useState(false)
    const [input, setInput] = useState('')
    const [mode, setMode] = useState<'search' | 'path' | 'add'>('search')
    const { performSearch } = useStore()

    // Path finder state
    const [pathSource, setPathSource] = useState('')
    const [pathTarget, setPathTarget] = useState('')
    const [pathResult, setPathResult] = useState<any>(null)
    const [pathLoading, setPathLoading] = useState(false)

    // Add node state
    const [newNodeId, setNewNodeId] = useState('')
    const [newNodeText, setNewNodeText] = useState('')
    const [addStatus, setAddStatus] = useState<'idle' | 'saving' | 'success' | 'error'>('idle')

    // Keyboard shortcut
    const handleKeyDown = useCallback((e: KeyboardEvent) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault()
            setIsOpen(prev => !prev)
        }
        if (e.key === 'Escape') {
            setIsOpen(false)
        }
    }, [])

    useEffect(() => {
        document.addEventListener('keydown', handleKeyDown)
        return () => document.removeEventListener('keydown', handleKeyDown)
    }, [handleKeyDown])

    const handleSearch = async () => {
        if (!input.trim()) return
        await performSearch(input.trim())
        setIsOpen(false)
        setInput('')
    }

    const handleFindPath = async () => {
        if (!pathSource.trim() || !pathTarget.trim()) return
        setPathLoading(true)
        setPathResult(null)
        try {
            const res = await fetch(`/path?source=${encodeURIComponent(pathSource)}&target=${encodeURIComponent(pathTarget)}`)
            const data = await res.json()
            setPathResult(data)
        } catch {
            setPathResult({ path: [], length: -1 })
        }
        setPathLoading(false)
    }

    const handleAddNode = async () => {
        if (!newNodeId.trim() || !newNodeText.trim()) return
        setAddStatus('saving')
        try {
            const res = await fetch('/nodes', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ cid: newNodeId, text: newNodeText })
            })
            if (res.ok) {
                setAddStatus('success')
                setTimeout(() => {
                    setNewNodeId('')
                    setNewNodeText('')
                    setAddStatus('idle')
                    setIsOpen(false)
                    window.location.reload()
                }, 600)
            } else setAddStatus('error')
        } catch {
            setAddStatus('error')
        }
    }

    const reset = () => {
        setInput('')
        setPathSource('')
        setPathTarget('')
        setPathResult(null)
        setNewNodeId('')
        setNewNodeText('')
        setAddStatus('idle')
    }

    if (!isOpen) return null

    return (
        <div className="fixed inset-0 z-[100] flex items-start justify-center pt-[15vh]" onClick={() => setIsOpen(false)}>
            {/* Backdrop */}
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />

            {/* Palette */}
            <div
                className="relative w-[520px] glass rounded-2xl shadow-2xl glow-brand animate-fadeIn overflow-hidden"
                onClick={e => e.stopPropagation()}
            >
                {/* Mode Tabs */}
                <div className="flex border-b border-white/5">
                    {[
                        { key: 'search', label: 'Search', icon: '⌕' },
                        { key: 'path', label: 'Path Finder', icon: '⇢' },
                        { key: 'add', label: 'Quick Add', icon: '+' },
                    ].map(tab => (
                        <button
                            key={tab.key}
                            onClick={() => { setMode(tab.key as any); reset() }}
                            className={`flex-1 py-3 text-xs font-semibold transition-all ${mode === tab.key
                                    ? 'text-brand-400 border-b-2 border-brand-500 bg-brand-600/5'
                                    : 'text-surface-200/30 hover:text-surface-200/60'
                                }`}
                        >
                            <span className="mr-1.5">{tab.icon}</span>
                            {tab.label}
                        </button>
                    ))}
                </div>

                <div className="p-4">
                    {/* ── Search Mode ── */}
                    {mode === 'search' && (
                        <div className="flex flex-col gap-3">
                            <div className="flex gap-2">
                                <input
                                    autoFocus
                                    value={input}
                                    onChange={e => setInput(e.target.value)}
                                    onKeyDown={e => e.key === 'Enter' && handleSearch()}
                                    placeholder="Search the knowledge graph..."
                                    className="flex-1 px-4 py-3 bg-white/5 border border-white/8 rounded-xl text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 font-medium"
                                />
                                <button onClick={handleSearch} className="px-4 py-3 bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold rounded-xl transition-all active:scale-95">
                                    Go
                                </button>
                            </div>
                            <p className="text-[10px] text-surface-200/20 text-center">Press Enter to search • Esc to close</p>
                        </div>
                    )}

                    {/* ── Path Finder Mode ── */}
                    {mode === 'path' && (
                        <div className="flex flex-col gap-3">
                            <p className="text-xs text-surface-200/40 mb-1">Find the shortest path between two nodes</p>
                            <div className="flex gap-2">
                                <input
                                    autoFocus
                                    value={pathSource}
                                    onChange={e => setPathSource(e.target.value)}
                                    placeholder="Source node (e.g., n1)"
                                    className="flex-1 px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 font-mono"
                                />
                                <span className="text-surface-200/20 flex items-center text-lg">→</span>
                                <input
                                    value={pathTarget}
                                    onChange={e => setPathTarget(e.target.value)}
                                    onKeyDown={e => e.key === 'Enter' && handleFindPath()}
                                    placeholder="Target node (e.g., n5)"
                                    className="flex-1 px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 font-mono"
                                />
                            </div>
                            <button
                                onClick={handleFindPath}
                                disabled={pathLoading}
                                className="w-full py-2.5 bg-brand-600 hover:bg-brand-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg transition-all active:scale-[0.98] flex items-center justify-center gap-2"
                            >
                                {pathLoading ? (
                                    <div className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                ) : (
                                    <>Find Path</>
                                )}
                            </button>

                            {/* Path Result */}
                            {pathResult && (
                                <div className="glass-light rounded-xl p-4 animate-fadeIn">
                                    {pathResult.length === -1 || pathResult.path.length === 0 ? (
                                        <p className="text-xs text-accent-rose text-center">No path found between these nodes</p>
                                    ) : (
                                        <>
                                            <div className="flex items-center justify-between mb-3">
                                                <span className="text-[10px] font-semibold text-surface-200/40 uppercase tracking-wider">Path Found</span>
                                                <span className="text-[10px] font-mono text-accent-emerald">{pathResult.length} hop{pathResult.length !== 1 ? 's' : ''}</span>
                                            </div>
                                            <div className="flex items-center gap-1 flex-wrap">
                                                {pathResult.path.map((nodeId: string, i: number) => (
                                                    <div key={nodeId} className="flex items-center gap-1">
                                                        <span className="px-2 py-1 bg-brand-600/20 border border-brand-500/20 rounded-md text-xs font-mono text-brand-300">
                                                            {nodeId}
                                                        </span>
                                                        {i < pathResult.path.length - 1 && (
                                                            <span className="text-accent-cyan text-sm">→</span>
                                                        )}
                                                    </div>
                                                ))}
                                            </div>
                                            {pathResult.edges?.map((edge: any, i: number) => (
                                                <div key={i} className="mt-2 text-[10px] text-surface-200/30 font-mono">
                                                    {edge.source} —[{edge.label}]→ {edge.target}
                                                </div>
                                            ))}
                                        </>
                                    )}
                                </div>
                            )}
                        </div>
                    )}

                    {/* ── Quick Add Mode ── */}
                    {mode === 'add' && (
                        <div className="flex flex-col gap-3">
                            <input
                                autoFocus
                                value={newNodeId}
                                onChange={e => setNewNodeId(e.target.value)}
                                placeholder="Node ID (e.g., n10)"
                                className="px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 font-mono"
                            />
                            <textarea
                                value={newNodeText}
                                onChange={e => setNewNodeText(e.target.value)}
                                placeholder="Knowledge content..."
                                rows={2}
                                className="px-3 py-2.5 bg-white/5 border border-white/8 rounded-lg text-sm text-white placeholder-surface-200/30 outline-none focus:border-brand-500/40 resize-none"
                            />
                            <button
                                onClick={handleAddNode}
                                disabled={addStatus === 'saving'}
                                className="w-full py-2.5 bg-brand-600 hover:bg-brand-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg transition-all active:scale-[0.98] flex items-center justify-center gap-2"
                            >
                                {addStatus === 'saving' ? (
                                    <div className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                                ) : addStatus === 'success' ? (
                                    <span className="text-accent-emerald">✓ Added!</span>
                                ) : addStatus === 'error' ? (
                                    <span className="text-accent-rose">Failed — try again</span>
                                ) : (
                                    'Add Node'
                                )}
                            </button>
                        </div>
                    )}
                </div>

                {/* Footer hint */}
                <div className="px-4 py-2 border-t border-white/5 flex justify-between text-[9px] text-surface-200/15 font-mono">
                    <span>Ctrl+K to toggle</span>
                    <span>Esc to close</span>
                </div>
            </div>
        </div>
    )
}
