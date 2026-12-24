import { useState } from 'react'
import { useStore } from '../store/useStore'

export function SearchBar() {
    const [input, setInput] = useState('')
    const [isFocused, setIsFocused] = useState(false)
    const { performSearch } = useStore()

    const handleSearch = async (e: React.FormEvent) => {
        e.preventDefault()
        if (!input.trim()) return
        await performSearch(input.trim())
    }

    return (
        <form onSubmit={handleSearch} className="relative w-full group">
            <div className={`relative rounded-xl transition-all duration-300 ${isFocused ? 'glow-brand' : ''}`}>
                <div className="absolute left-3.5 top-1/2 -translate-y-1/2 text-surface-200/40">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                        <circle cx="11" cy="11" r="8" />
                        <path d="m21 21-4.35-4.35" />
                    </svg>
                </div>
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onFocus={() => setIsFocused(true)}
                    onBlur={() => setIsFocused(false)}
                    placeholder="Search knowledge graph..."
                    className="w-full pl-10 pr-20 py-2.5 bg-white/5 border border-white/8 rounded-xl text-sm text-white placeholder-surface-200/30 focus:border-brand-500/40 focus:bg-white/8 outline-none transition-all duration-300 font-medium"
                />
                <button
                    type="submit"
                    className="absolute right-1.5 top-1/2 -translate-y-1/2 px-3 py-1.5 bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold rounded-lg transition-all duration-200 active:scale-95 shadow-lg shadow-brand-600/20"
                >
                    Search
                </button>
            </div>
        </form>
    )
}
