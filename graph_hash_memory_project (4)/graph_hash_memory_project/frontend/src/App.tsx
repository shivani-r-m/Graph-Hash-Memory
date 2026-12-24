import { SearchBar } from './components/SearchBar'
import { GraphViz } from './components/GraphViz'
import { GraphViz3D } from './components/GraphViz3D'
import { ResultsPanel } from './components/ResultsPanel'
import { Sidebar } from './components/Sidebar'
import { CommandPalette } from './components/CommandPalette'
import { NodeInspector } from './components/NodeInspector'
import { AnalyticsDashboard } from './components/AnalyticsDashboard'
import { useStore } from './store/useStore'

function App() {
  const { activeView, viewMode, setViewMode, selectedNodeId, setSelectedNodeId } = useStore()

  return (
    <div className="flex h-screen w-full bg-surface-950 text-surface-50 overflow-hidden font-sans selection:bg-brand-500/30">
      {/* Search Header */}
      <div className="fixed top-0 left-0 right-0 h-16 glass z-40 px-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg gradient-border p-[1px]">
            <div className="w-full h-full bg-surface-900 rounded-[7px] flex items-center justify-center font-black text-brand-400 text-sm">
              M
            </div>
          </div>
          <div>
            <h1 className="text-sm font-bold tracking-tight text-glow">MindGraph</h1>
            <div className="text-[9px] font-mono text-surface-200/30 uppercase tracking-[0.2em]">Knowledge Retrieval</div>
          </div>
        </div>

        <div className="flex-1 max-w-2xl px-12">
          <SearchBar />
        </div>

        <div className="flex items-center gap-4">
          {activeView === 'graph' && (
            <div className="flex items-center bg-black/40 rounded-full p-1 border border-white/5">
              <button
                onClick={() => setViewMode('2d')}
                className={`px-3 py-1 text-[10px] font-bold rounded-full transition-all ${viewMode === '2d' ? 'bg-brand-500 text-white shadow-lg shadow-brand-500/20' : 'text-surface-200/40 hover:text-surface-200'}`}
              >
                2D
              </button>
              <button
                onClick={() => setViewMode('3d')}
                className={`px-3 py-1 text-[10px] font-bold rounded-full transition-all ${viewMode === '3d' ? 'bg-brand-500 text-white shadow-lg shadow-brand-500/20' : 'text-surface-200/40 hover:text-surface-200'}`}
              >
                3D
              </button>
            </div>
          )}
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-accent-cyan ring-2 ring-brand-500/20 flex items-center justify-center text-xs font-bold text-white uppercase">
            U
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="flex-1 flex pt-16 relative">
        <Sidebar />

        <div className="flex-1 relative bg-surface-950">
          {activeView === 'graph' ? (
            viewMode === '2d' ? <GraphViz /> : <GraphViz3D />
          ) : (
            <AnalyticsDashboard />
          )}
        </div>

        <ResultsPanel />
      </main>

      {/* Overlays */}
      <CommandPalette />
      <NodeInspector nodeId={selectedNodeId} onClose={() => setSelectedNodeId(null)} />
    </div>
  )
}

export default App
