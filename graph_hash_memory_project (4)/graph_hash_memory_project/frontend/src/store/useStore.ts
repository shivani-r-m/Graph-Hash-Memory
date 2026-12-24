import { create } from 'zustand'

interface Node {
    id: string
    text: string
    score?: number
    x?: number
    y?: number
    z?: number
}

interface Link {
    source: string | Node
    target: string | Node
    label?: string
}

interface State {
    query: string
    results: any[]
    nodes: Node[]
    links: Link[]
    isLoading: boolean
    graphData: { nodes: Node[], links: Link[] }
    searchHistory: string[]
    activeView: 'graph' | 'analytics'
    viewMode: '2d' | '3d'
    selectedNodeId: string | null

    setQuery: (q: string) => void
    setResults: (r: any[]) => void
    setGraphData: (data: { nodes: Node[], links: Link[] }) => void
    setIsLoading: (b: boolean) => void
    performSearch: (query: string) => Promise<void>
    setActiveView: (view: 'graph' | 'analytics') => void
    setViewMode: (mode: '2d' | '3d') => void
    setSelectedNodeId: (id: string | null) => void
}

export const useStore = create<State>((set, get) => ({
    query: '',
    results: [],
    nodes: [],
    links: [],
    isLoading: false,
    graphData: { nodes: [], links: [] },
    searchHistory: [],
    activeView: 'graph',
    viewMode: '2d',
    selectedNodeId: null,

    setQuery: (q) => set({ query: q }),
    setResults: (r) => set({ results: r }),
    setGraphData: (data) => set({ graphData: data }),
    setIsLoading: (b) => set({ isLoading: b }),
    setActiveView: (view) => set({ activeView: view }),
    setViewMode: (mode) => set({ viewMode: mode }),
    setSelectedNodeId: (id) => set({ selectedNodeId: id }),

    performSearch: async (query: string) => {
        set({ query, isLoading: true })
        try {
            const res = await fetch(`/search?query=${encodeURIComponent(query)}`)
            const data = await res.json()
            const results = data.results || []
            const history = get().searchHistory
            const updatedHistory = [query, ...history.filter(h => h !== query)].slice(0, 10)
            set({ results, searchHistory: updatedHistory, isLoading: false })
        } catch (err) {
            console.error('Search error:', err)
            set({ isLoading: false })
        }
    }
}))
