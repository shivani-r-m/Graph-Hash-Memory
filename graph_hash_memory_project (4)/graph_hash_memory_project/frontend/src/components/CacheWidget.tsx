import { useEffect, useState } from 'react'

export function CacheWidget() {
    const [stats, setStats] = useState<any>(null)

    useEffect(() => {
        const fetchStats = () => {
            fetch('/stats')
                .then(res => res.json())
                .then(setStats)
                .catch(() => { })
        }
        fetchStats()
        const interval = setInterval(fetchStats, 5000)
        return () => clearInterval(interval)
    }, [])

    if (!stats) return null

    const hitRate = stats.hit_rate?.toFixed(0) || 0

    return (
        <div className="flex items-center gap-3 text-[10px] font-mono">
            <div className="flex items-center gap-1.5">
                <div className={`w-1.5 h-1.5 rounded-full ${Number(hitRate) > 50 ? 'bg-accent-emerald' : 'bg-accent-amber'}`} />
                <span className="text-surface-200/40">
                    Cache <span className="text-accent-emerald font-bold">{hitRate}%</span>
                </span>
            </div>
            <span className="text-surface-200/20">|</span>
            <span className="text-surface-200/30">
                {stats.total_queries}q
            </span>
        </div>
    )
}
