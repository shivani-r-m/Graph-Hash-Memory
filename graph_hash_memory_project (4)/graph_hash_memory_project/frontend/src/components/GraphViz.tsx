import { useEffect, useRef, useState } from 'react'
import * as d3 from 'd3'
import { useStore } from '../store/useStore'

export function GraphViz() {
    const svgRef = useRef<SVGSVGElement>(null)
    const containerRef = useRef<HTMLDivElement>(null)
    const { setGraphData, graphData, selectedNodeId, setSelectedNodeId } = useStore()
    const nodes = graphData.nodes
    const links = graphData.links
    const [clusters, setClusters] = useState<any[]>([])

    // Fetch graph data + clusters on mount
    useEffect(() => {
        fetch('/graph')
            .then(res => res.json())
            .then(data => {
                setGraphData({
                    nodes: data.nodes.map((n: any) => ({ ...n })),
                    links: data.links.map((l: any) => ({ ...l }))
                })
            })
            .catch(err => console.error("Graph fetch failed", err))

        fetch('/clusters')
            .then(res => res.json())
            .then(data => setClusters(data.clusters || []))
            .catch(() => { })
    }, [setGraphData])

    // Build node-to-color map based on type/domain
    const getNodeColor = (d: any) => {
        switch (d.type) {
            case 'education': return '#fbbf24'
            case 'healthcare': return '#34d399'
            case 'computer_science': return '#22d3ee'
            default: return '#6366f1'
        }
    }

    // D3 Force Graph
    useEffect(() => {
        if (!svgRef.current || nodes.length === 0) return

        const width = containerRef.current?.clientWidth || 800
        const height = containerRef.current?.clientHeight || 600

        const svg = d3.select(svgRef.current)
        svg.selectAll("*").remove()

        // Defs for glows
        const defs = svg.append("defs")
        const filter = defs.append("filter").attr("id", "glow")
        filter.append("feGaussianBlur").attr("stdDeviation", "4").attr("result", "coloredBlur")
        const feMerge = filter.append("feMerge")
        feMerge.append("feMergeNode").attr("in", "coloredBlur")
        feMerge.append("feMergeNode").attr("in", "SourceGraphic")

        const g = svg.append("g")
        const zoom = d3.zoom<SVGSVGElement, unknown>()
            .scaleExtent([0.1, 8])
            .on("zoom", (event) => g.attr("transform", event.transform))
        svg.call(zoom)

        const simulation = d3.forceSimulation(nodes as any)
            .force("link", d3.forceLink(links).id((d: any) => d.id).distance(130))
            .force("charge", d3.forceManyBody().strength(-400))
            .force("center", d3.forceCenter(width / 2, height / 2))
            .force("collide", d3.forceCollide(40))

        // Links
        const link = g.append("g")
            .selectAll("line")
            .data(links)
            .join("line")
            .attr("stroke", "rgba(99, 102, 241, 0.15)")
            .attr("stroke-width", 1.5)

        // Edge labels
        const edgeLabel = g.append("g")
            .selectAll("text")
            .data(links)
            .join("text")
            .text((d: any) => d.label || '')
            .attr("font-size", 7)
            .attr("font-family", "'JetBrains Mono', monospace")
            .attr("fill", "rgba(148, 163, 184, 0.2)")
            .attr("text-anchor", "middle")

        // Node outer ring
        const nodeRing = g.append("g")
            .selectAll("circle")
            .data(nodes)
            .join("circle")
            .attr("class", "node-ring")
            .attr("r", 14)
            .attr("fill", "none")
            .attr("stroke", (n: any) => n.id === selectedNodeId ? "#22d3ee" : "transparent")
            .attr("stroke-width", 2)

        // Nodes
        const node = g.append("g")
            .selectAll("circle")
            .data(nodes)
            .join("circle")
            .attr("r", 8)
            .attr("fill", (d: any) => getNodeColor(d))
            .attr("stroke", (d: any) => getNodeColor(d) + "80")
            .attr("stroke-width", 2)
            .attr("filter", "url(#glow)")
            .style("cursor", "pointer")
            .call(d3.drag<any, any>()
                .on("start", dragstarted)
                .on("drag", dragged)
                .on("end", dragended))

        // Click handler
        node.on("click", (_event: any, d: any) => {
            setSelectedNodeId(d.id)
        })

        // Labels
        const label = g.append("g")
            .selectAll("text")
            .data(nodes)
            .join("text")
            .text((d: any) => d.id)
            .attr("font-size", 9)
            .attr("font-family", "'JetBrains Mono', monospace")
            .attr("dx", 15)
            .attr("dy", 4)
            .attr("fill", "rgba(148, 163, 184, 0.4)")
            .style("pointer-events", "none")

        // Hover effects
        node.on("mouseover", function (_event: any, d: any) {
            d3.select(this)
                .transition().duration(200)
                .attr("r", 12)

            link.attr("stroke", (l: any) => {
                const isConnected = l.source.id === d.id || l.target.id === d.id
                return isConnected ? "rgba(34, 211, 238, 0.4)" : "rgba(99, 102, 241, 0.05)"
            }).attr("stroke-width", (l: any) => (l.source.id === d.id || l.target.id === d.id) ? 2 : 1)
        })
        node.on("mouseout", function (_event: any, d: any) {
            d3.select(this)
                .transition().duration(200)
                .attr("r", 8)
            link.attr("stroke", "rgba(99, 102, 241, 0.15)").attr("stroke-width", 1.5)
        })

        simulation.on("tick", () => {
            link.attr("x1", (d: any) => d.source.x)
                .attr("y1", (d: any) => d.source.y)
                .attr("x2", (d: any) => d.target.x)
                .attr("y2", (d: any) => d.target.y)
            edgeLabel.attr("x", (d: any) => (d.source.x + d.target.x) / 2)
                .attr("y", (d: any) => (d.source.y + d.target.y) / 2)
            node.attr("cx", (d: any) => d.x).attr("cy", (d: any) => d.y)
            nodeRing.attr("cx", (d: any) => d.x).attr("cy", (d: any) => d.y)
            label.attr("x", (d: any) => d.x).attr("y", (d: any) => d.y)
        })

        function dragstarted(event: any) {
            if (!event.active) simulation.alphaTarget(0.3).restart()
            event.subject.fx = event.subject.x
            event.subject.fy = event.subject.y
        }
        function dragged(event: any) {
            event.subject.fx = event.x
            event.subject.fy = event.y
        }
        function dragended(event: any) {
            if (!event.active) simulation.alphaTarget(0)
            event.subject.fx = null
            event.subject.fy = null
        }

        return () => { simulation.stop() }
    }, [nodes, links, clusters, selectedNodeId])

    return (
        <div ref={containerRef} className="w-full h-full overflow-hidden relative">
            <svg ref={svgRef} className="w-full h-full" />

            {/* Stats overlay */}
            <div className="absolute top-4 left-4 glass-light px-3 py-2 rounded-lg pointer-events-none select-none">
                <div className="flex items-center gap-4 text-[10px] font-mono">
                    <span className="text-surface-200/40">
                        Nodes: <span className="text-brand-400 font-semibold">{nodes.length}</span>
                    </span>
                    <span className="text-surface-200/40">
                        Edges: <span className="text-accent-cyan font-semibold">{links.length}</span>
                    </span>
                </div>
            </div>

            {/* Keyboard hint */}
            <div className="absolute bottom-4 right-4 glass-light px-3 py-2 rounded-lg pointer-events-none select-none text-[9px] font-mono text-surface-200/20">
                Click node to inspect • Ctrl+K for commands
            </div>
        </div>
    )
}
