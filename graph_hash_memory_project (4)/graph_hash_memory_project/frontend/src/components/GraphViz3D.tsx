import { useRef, useCallback } from 'react'
import ForceGraph3D from 'react-force-graph-3d'
import { useStore } from '../store/useStore'
import * as THREE from 'three'

export function GraphViz3D() {
    const fgRef = useRef<any>()
    const { graphData, setSelectedNodeId } = useStore()

    const handleNodeClick = useCallback((node: any) => {
        // Aim at node from outside it
        const distance = 80
        const distRatio = 1 + distance / Math.hypot(node.x, node.y, node.z)

        fgRef.current.cameraPosition(
            { x: node.x * distRatio, y: node.y * distRatio, z: node.z * distRatio }, // new pos
            node, // lookAt pos
            1200  // ms transition duration
        )
        setSelectedNodeId(node.id)
    }, [setSelectedNodeId])

    const getNodeColor = (node: any) => {
        switch (node.type) {
            case 'education': return '#fbbf24' // accent-amber
            case 'healthcare': return '#34d399' // accent-emerald
            case 'computer_science': return '#22d3ee' // accent-cyan
            default: return '#6366f1' // brand-500
        }
    }

    return (
        <div className="w-full h-full relative dot-grid">
            <ForceGraph3D
                ref={fgRef}
                graphData={graphData}
                nodeLabel={(node: any) => `
                    <div class="glass p-2 rounded-lg border border-white/10">
                        <div class="text-brand-400 font-bold text-[10px] mb-1">${node.id}</div>
                        <div class="text-[11px] text-white w-48 leading-tight">${node.text}</div>
                    </div>
                `}
                nodeColor={getNodeColor}
                nodeResolution={24}
                nodeRelSize={6}

                // Link styling
                linkColor={() => 'rgba(99, 102, 241, 0.15)'}
                linkWidth={0.5}
                linkDirectionalParticles={2}
                linkDirectionalParticleSpeed={0.005}
                linkDirectionalParticleWidth={1.5}
                linkDirectionalParticleColor={() => '#6366f1'}

                // Interaction
                onNodeClick={handleNodeClick}
                backgroundColor="#020617"
                showNavInfo={false}

                // Bloom effect simulation via Sprite Material
                nodeThreeObject={(node: any) => {
                    const color = getNodeColor(node)
                    const mesh = new THREE.Mesh(
                        new THREE.SphereGeometry(1),
                        new THREE.MeshLambertMaterial({
                            color,
                            transparent: true,
                            opacity: 0.9
                        })
                    )

                    // Add a subtle glow sprite
                    const spriteMaterial = new THREE.SpriteMaterial({
                        map: new THREE.TextureLoader().load('https://threejs.org/examples/textures/lensflare/lensflare0.png'),
                        color: new THREE.Color(color),
                        transparent: true,
                        opacity: 0.4,
                        blending: THREE.AdditiveBlending
                    })
                    const sprite = new THREE.Sprite(spriteMaterial)
                    sprite.scale.set(12, 12, 12)
                    mesh.add(sprite)

                    return mesh
                }}
            />

            {/* Control hint */}
            <div className="absolute bottom-6 left-6 glass px-3 py-2 rounded-lg text-[10px] font-mono text-surface-200/40 pointer-events-none">
                <div className="flex items-center gap-2">
                    <span className="text-brand-400">Orbit</span> Left Click
                </div>
                <div className="flex items-center gap-2">
                    <span className="text-brand-400">Zoom</span> Scroll
                </div>
                <div className="flex items-center gap-2">
                    <span className="text-brand-400">Pan</span> Right Click
                </div>
            </div>
        </div>
    )
}
