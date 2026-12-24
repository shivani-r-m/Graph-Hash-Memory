import { useEffect, useState } from 'react'
import { useStore } from '../store/useStore'

export function AnalyticsDashboard() {
    const { graphData } = useStore()
    const [stats, setStats] = useState<any>(null)
    const [history, setHistory] = useState<number[]>([])

    useEffect(() => {
        const fetchStats = () => {
            fetch('/stats')
                .then(res => res.json())
                .then(data => {
                    setStats(data)
                    // Use server history if available, otherwise fallback to local accumulation
                    if (data.history && Array.isArray(data.history) && data.history.length > 0) {
                        setHistory(data.history)
                    } else {
                        setHistory(prev => [...prev.slice(-19), data.hit_rate || 0])
                    }
                })
                .catch(() => { })
        }
        fetchStats()
        const interval = setInterval(fetchStats, 3000)
        return () => clearInterval(interval)
    }, [])

    const nodeCount = graphData.nodes.length
    const edgeCount = graphData.links.length
    const density = nodeCount > 1 ? ((2 * edgeCount) / (nodeCount * (nodeCount - 1)) * 100) : 0

    // Count connections per node for the bar chart
    const connectionMap: Record<string, number> = {}
    graphData.links.forEach((l: any) => {
        const src = typeof l.source === 'string' ? l.source : l.source?.id
        const tgt = typeof l.target === 'string' ? l.target : l.target?.id
        if (src) connectionMap[src] = (connectionMap[src] || 0) + 1
        if (tgt) connectionMap[tgt] = (connectionMap[tgt] || 0) + 1
    })
    const barData = Object.entries(connectionMap).sort((a, b) => b[1] - a[1]).slice(0, 8)
    const maxConnections = Math.max(...barData.map(d => d[1]), 1)

    return (
        <div className="w-full h-full overflow-y-auto p-6 animate-fadeIn">
            <div className="max-w-5xl mx-auto">
                {/* Header */}
                <div className="mb-6">
                    <h2 className="text-xl font-bold text-white">Analytics Dashboard</h2>
                    <p className="text-xs text-surface-200/40 mt-1">Real-time knowledge graph metrics</p>
                </div>

                {/* ── Stat Cards ── */}
                <div className="grid grid-cols-4 gap-4 mb-6">
                    <StatCard label="Total Nodes" value={nodeCount} color="brand" icon={<NodeIcon />} />
                    <StatCard label="Total Edges" value={edgeCount} color="cyan" icon={<EdgeIcon />} />
                    <StatCard label="Graph Density" value={`${density.toFixed(1)}%`} color="amber" icon={<DensityIcon />} />
                    <StatCard label="Avg Degree" value={nodeCount > 0 ? (2 * edgeCount / nodeCount).toFixed(1) : '0'} color="emerald" icon={<DegreeIcon />} />
                </div>

                <div className="grid grid-cols-2 gap-4 mb-6">
                    {/* ── Node Connections Bar Chart ── */}
                    <div className="glass-light rounded-2xl p-5">
                        <h3 className="text-xs font-semibold text-white mb-4 flex items-center gap-2">
                            <div className="w-1.5 h-1.5 rounded-full bg-brand-500" />
                            Node Connections
                        </h3>
                        <div className="flex flex-col gap-2.5">
                            {barData.map(([name, count]) => (
                                <div key={name} className="flex items-center gap-3">
                                    <span className="text-[10px] font-mono text-surface-200/50 w-16 truncate text-right">{name}</span>
                                    <div className="flex-1 h-5 bg-white/3 rounded-full overflow-hidden">
                                        <div
                                            className="h-full rounded-full bg-gradient-to-r from-brand-600 to-accent-cyan transition-all duration-700"
                                            style={{ width: `${(count / maxConnections) * 100}%` }}
                                        />
                                    </div>
                                    <span className="text-[10px] font-mono font-bold text-brand-400 w-6 text-right">{count}</span>
                                </div>
                            ))}
                            {barData.length === 0 && (
                                <p className="text-xs text-surface-200/20 text-center py-4">No connections yet</p>
                            )}
                        </div>
                    </div>

                    {/* ── Cache Hit Rate Sparkline ── */}
                    <div className="glass-light rounded-2xl p-5">
                        <h3 className="text-xs font-semibold text-white mb-4 flex items-center gap-2">
                            <div className="w-1.5 h-1.5 rounded-full bg-accent-emerald" />
                            Cache Hit Rate Over Time
                        </h3>
                        <div className="h-32 flex items-end gap-1">
                            {history.map((val, i) => (
                                <div key={i} className="flex-1 flex flex-col items-center justify-end h-full">
                                    <div
                                        className="w-full rounded-t transition-all duration-500"
                                        style={{
                                            height: `${Math.max(val, 2)}%`,
                                            background: val > 60
                                                ? 'linear-gradient(to top, #059669, #34d399)'
                                                : val > 30
                                                    ? 'linear-gradient(to top, #d97706, #fbbf24)'
                                                    : 'linear-gradient(to top, #dc2626, #fb7185)'
                                        }}
                                    />
                                </div>
                            ))}
                            {history.length === 0 && (
                                <div className="w-full h-full flex items-center justify-center">
                                    <p className="text-xs text-surface-200/20">Collecting data...</p>
                                </div>
                            )}
                        </div>
                        <div className="flex justify-between mt-2 text-[9px] text-surface-200/20 font-mono">
                            <span>oldest</span>
                            <span>now</span>
                        </div>
                    </div>
                </div>

                {/* ── Cache Stats Row ── */}
                {stats && (
                    <div className="grid grid-cols-4 gap-4">
                        <MiniStat label="Cache Hits" value={stats.hits} color="text-accent-emerald" />
                        <MiniStat label="Cache Misses" value={stats.misses} color="text-accent-rose" />
                        <MiniStat label="Hit Rate" value={`${stats.hit_rate?.toFixed(1)}%`} color="text-accent-amber" />
                        <MiniStat label="Total Queries" value={stats.total_queries} color="text-white" />
                    </div>
                )}
            </div>
        </div>
    )
}

// ── Sub-components ──

function StatCard({ label, value, color, icon }: { label: string; value: string | number; color: string; icon: React.ReactNode }) {
    const borderColors: Record<string, string> = {
        brand: 'border-brand-500/20',
        cyan: 'border-accent-cyan/20',
        amber: 'border-accent-amber/20',
        emerald: 'border-accent-emerald/20'
    }
    const textColors: Record<string, string> = {
        brand: 'text-brand-400',
        cyan: 'text-accent-cyan',
        amber: 'text-accent-amber',
        emerald: 'text-accent-emerald'
    }
    return (
        <div className={`glass-light rounded-2xl p-4 border ${borderColors[color]} hover:bg-white/5 transition-colors`}>
            <div className="flex items-center justify-between mb-3">
                <span className="text-surface-200/40 text-[10px] font-semibold uppercase tracking-wider">{label}</span>
                <div className={`${textColors[color]} opacity-40`}>{icon}</div>
            </div>
            <span className={`text-2xl font-bold ${textColors[color]} font-mono`}>{value}</span>
        </div>
    )
}

function MiniStat({ label, value, color }: { label: string; value: string | number; color: string }) {
    return (
        <div className="glass-light rounded-xl p-3 flex items-center justify-between">
            <span className="text-[10px] text-surface-200/40 font-medium">{label}</span>
            <span className={`text-sm font-bold font-mono ${color}`}>{value}</span>
        </div>
    )
}

// ── Icons ──
function NodeIcon() {
    return <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="3" /><path d="M12 2v4m0 12v4M2 12h4m12 0h4" /></svg>
}
function EdgeIcon() {
    return <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M18 6L6 18M6 6l12 12" /></svg>
}
function DensityIcon() {
    return <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2" /><path d="M3 9h18M9 3v18" /></svg>
}
function DegreeIcon() {
    return <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 3v18h18" /><path d="m18 9-5 5-4-4-6 6" /></svg>
}
