import { useState, useEffect } from 'react'
import { useStore } from '../store/useStore'

interface Props {
    nodeId: string | null
    onClose: () => void
}

export function NodeInspector({ nodeId, onClose }: Props) {
    const [data, setData] = useState<any>(null)
    const [suggestions, setSuggestions] = useState<any[]>([])
    const [loading, setLoading] = useState(false)
    const [tab, setTab] = useState<'info' | 'suggest'>('info')
    const [linkingId, setLinkingId] = useState<string | null>(null)
    const [linkedIds, setLinkedIds] = useState<Set<string>>(new Set())
    const { setGraphData } = useStore()

    useEffect(() => {
        if (!nodeId) return
        setLoading(true)
        setTab('info')
        setSuggestions([])

        fetch(`/neighbors/${nodeId}`)
            .then(res => res.json())
            .then(setData)
            .catch(() => setData(null))
            .finally(() => setLoading(false))
    }, [nodeId])

    const loadSuggestions = () => {
        if (!nodeId) return
        setTab('suggest')
        fetch(`/suggest?node_id=${nodeId}`)
            .then(res => res.json())
            .then(d => setSuggestions(d.suggestions || []))
            .catch(() => setSuggestions([]))
    }

    const handleAddEdge = async (targetId: string) => {
        if (!nodeId) return
        setLinkingId(targetId)
        try {
            const res = await fetch('/edges', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ source: nodeId, target: targetId, relation: 'related_to' })
            })
            if (!res.ok) throw new Error('Failed to add edge')

            // Mark as linked for visual feedback
            setLinkedIds(prev => new Set(prev).add(targetId))

            // Refresh graph data so the new edge appears in visualization
            const graphRes = await fetch('/graph')
            const graphData = await graphRes.json()
            setGraphData({
                nodes: graphData.nodes.map((n: any) => ({ ...n })),
                links: graphData.links.map((l: any) => ({ ...l }))
            })

            // Remove from suggestions after a brief delay for feedback
            setTimeout(() => {
                setSuggestions(prev => prev.filter(s => s.id !== targetId))
            }, 800)
        } catch (err) {
            console.error('Failed to add edge:', err)
        } finally {
            setLinkingId(null)
        }
    }

    const handleDelete = async () => {
        if (!nodeId || !confirm(`Delete node "${nodeId}"?`)) return
        await fetch(`/nodes/${nodeId}`, { method: 'DELETE' })
        onClose()
        window.location.reload()
    }

    if (!nodeId) return null

    return (
        <div className="absolute top-4 right-4 w-80 glass rounded-2xl shadow-2xl glow-brand z-40 animate-fadeIn overflow-hidden">
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-white/5">
                <div className="flex items-center gap-2">
                    <div className="w-2.5 h-2.5 rounded-full bg-brand-500 animate-pulse" />
                    <span className="text-xs font-bold text-white">Node Inspector</span>
                </div>
                <button onClick={onClose} className="text-surface-200/30 hover:text-white transition-colors text-lg leading-none">&times;</button>
            </div>

            {loading ? (
                <div className="flex items-center justify-center py-10">
                    <div className="w-6 h-6 border-2 border-brand-500/20 border-t-brand-500 rounded-full animate-spin" />
                </div>
            ) : data ? (
                <>
                    {/* Node Info */}
                    <div className="px-4 py-3 border-b border-white/5">
                        <div className="flex items-center justify-between mb-1">
                            <div className="flex items-center gap-2">
                                <span className="text-xs font-mono font-bold text-brand-400">{data.node.id}</span>
                                {data.node.type && data.node.type !== 'concept' && (
                                    <span className={`text-[9px] px-1.5 py-0.5 rounded font-semibold uppercase tracking-wider ${data.node.type === 'education' ? 'bg-accent-amber/10 text-accent-amber' :
                                            data.node.type === 'healthcare' ? 'bg-accent-emerald/10 text-accent-emerald' :
                                                data.node.type === 'computer_science' ? 'bg-accent-cyan/10 text-accent-cyan' :
                                                    'bg-white/5 text-surface-200/30'
                                        }`}>
                                        {data.node.type === 'computer_science' ? 'CS' : data.node.type}
                                    </span>
                                )}
                            </div>
                            {data.node.wiki_url && (
                                <a
                                    href={data.node.wiki_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="flex items-center gap-1 text-[10px] font-semibold text-brand-400 hover:text-accent-cyan transition-colors"
                                >
                                    <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round">
                                        <path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6" />
                                        <polyline points="15,3 21,3 21,9" />
                                        <line x1="10" y1="14" x2="21" y2="3" />
                                    </svg>
                                    Wiki
                                </a>
                            )}
                        </div>
                        <p className="text-xs text-surface-200/60 leading-relaxed">{data.node.text}</p>
                        <div className="mt-2 text-[10px] text-surface-200/25 font-mono">Degree: {data.degree}</div>
                    </div>

                    {/* Tabs */}
                    <div className="flex border-b border-white/5">
                        <button
                            onClick={() => setTab('info')}
                            className={`flex-1 py-2 text-[10px] font-semibold transition-all ${tab === 'info' ? 'text-brand-400 border-b border-brand-500' : 'text-surface-200/25'}`}
                        >
                            Connections
                        </button>
                        <button
                            onClick={loadSuggestions}
                            className={`flex-1 py-2 text-[10px] font-semibold transition-all ${tab === 'suggest' ? 'text-accent-cyan border-b border-accent-cyan' : 'text-surface-200/25'}`}
                        >
                            Suggestions ✨
                        </button>
                    </div>

                    <div className="max-h-48 overflow-y-auto p-3">
                        {tab === 'info' && (
                            <div className="flex flex-col gap-1.5">
                                {data.outgoing?.map((n: any) => (
                                    <div key={`o-${n.id}`} className="flex items-center gap-2 px-2.5 py-1.5 glass-light rounded-lg">
                                        <span className="text-accent-cyan text-[10px]">→</span>
                                        <span className="text-[10px] font-mono text-brand-300">{n.id}</span>
                                        <span className="text-[9px] text-surface-200/20 px-1 bg-white/3 rounded">{n.relation}</span>
                                    </div>
                                ))}
                                {data.incoming?.map((n: any) => (
                                    <div key={`i-${n.id}`} className="flex items-center gap-2 px-2.5 py-1.5 glass-light rounded-lg">
                                        <span className="text-accent-emerald text-[10px]">←</span>
                                        <span className="text-[10px] font-mono text-brand-300">{n.id}</span>
                                        <span className="text-[9px] text-surface-200/20 px-1 bg-white/3 rounded">{n.relation}</span>
                                    </div>
                                ))}
                                {data.outgoing?.length === 0 && data.incoming?.length === 0 && (
                                    <p className="text-[10px] text-surface-200/20 text-center py-4">No connections</p>
                                )}
                            </div>
                        )}

                        {tab === 'suggest' && (
                            <div className="flex flex-col gap-1.5">
                                {suggestions.map((s: any) => (
                                    <div key={s.id} className="flex flex-col gap-2 p-2.5 glass-light rounded-lg group">
                                        <div className="flex items-center justify-between">
                                            <div className="flex items-center gap-1.5">
                                                <span className="text-[10px] font-mono text-brand-300">{s.id}</span>
                                                {s.type && s.type !== 'concept' && (
                                                    <span className={`text-[8px] px-1 py-0.5 rounded font-bold uppercase tracking-tighter ${s.type === 'education' ? 'bg-accent-amber/10 text-accent-amber' :
                                                            s.type === 'healthcare' ? 'bg-accent-emerald/10 text-accent-emerald' :
                                                                s.type === 'computer_science' ? 'bg-accent-cyan/10 text-accent-cyan' :
                                                                    'bg-white/5 text-surface-200/20'
                                                        }`}>
                                                        {s.type === 'computer_science' ? 'CS' : s.type}
                                                    </span>
                                                )}
                                            </div>
                                            <span className="text-[9px] font-mono text-accent-amber">{(s.similarity * 100).toFixed(0)}%</span>
                                        </div>
                                        <span className="text-[9px] text-surface-200/40 line-clamp-2">{s.text}</span>
                                        <div className="flex justify-end gap-2 mt-1">
                                            {s.wiki_url && (
                                                <a
                                                    href={s.wiki_url}
                                                    target="_blank"
                                                    rel="noopener noreferrer"
                                                    className="px-2 py-1 text-[9px] font-bold text-surface-200/30 hover:text-brand-400 transition-colors"
                                                >
                                                    View Wiki
                                                </a>
                                            )}
                                            <button
                                                onClick={() => handleAddEdge(s.id)}
                                                disabled={linkingId === s.id || linkedIds.has(s.id)}
                                                className={`px-3 py-1 text-[9px] font-bold rounded transition-colors ${linkedIds.has(s.id)
                                                        ? 'bg-accent-emerald/20 text-accent-emerald cursor-default'
                                                        : linkingId === s.id
                                                            ? 'bg-white/5 text-surface-200/30 cursor-wait'
                                                            : 'bg-accent-emerald/10 hover:bg-accent-emerald/20 text-accent-emerald'
                                                    }`}
                                            >
                                                {linkedIds.has(s.id) ? '✓ Linked' : linkingId === s.id ? '...' : 'Link'}
                                            </button>
                                        </div>
                                    </div>
                                ))}
                                {suggestions.length === 0 && (
                                    <p className="text-[10px] text-surface-200/20 text-center py-4">No suggestions found</p>
                                )}
                            </div>
                        )}
                    </div>

                    {/* Actions */}
                    <div className="p-3 border-t border-white/5">
                        <button
                            onClick={handleDelete}
                            className="w-full py-2 text-[10px] font-semibold text-accent-rose/60 hover:text-accent-rose hover:bg-accent-rose/5 rounded-lg transition-colors"
                        >
                            Delete Node
                        </button>
                    </div>
                </>
            ) : (
                <div className="p-6 text-center text-xs text-surface-200/20">Node not found</div>
            )}
        </div>
    )
}
