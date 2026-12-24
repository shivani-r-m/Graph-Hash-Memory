// app.js

const elem = document.getElementById('3d-graph');
let Graph = null;
let graphData = { nodes: [], links: [] };

// Initialize Graph
function initGraph() {
    Graph = ForceGraph3D()
        (elem)
        .backgroundColor('#0d1117')
        .nodeLabel('name')
        .nodeColor(node => node.color || '#58a6ff')
        .linkColor(() => 'rgba(255,255,255,0.2)')
        .onNodeClick(node => {
            // Aim at node from outside it
            const distance = 40;
            const distRatio = 1 + distance / Math.hypot(node.x, node.y, node.z);

            Graph.cameraPosition(
                { x: node.x * distRatio, y: node.y * distRatio, z: node.z * distRatio }, // new position
                node, // lookAt ({ x, y, z })
                3000  // ms transition duration
            );

            showDetails(node);
        });

    // Fetch data
    fetch('/graph')
        .then(res => res.json())
        .then(data => {
            // Transform data to {nodes, links} format expected by 3d-force-graph
            const nodes = [];
            const links = [];

            if (data.entities) {
                data.entities.forEach(ent => {
                    nodes.push({ id: ent.name, name: ent.name, ...ent });
                    if (ent.edges) {
                        ent.edges.forEach(edge => {
                            links.push({ source: ent.name, target: edge.dst, type: edge.rel });
                        });
                    }
                });
            }

            graphData = { nodes, links };
            Graph.graphData(graphData);

            document.getElementById('node-count').innerText = nodes.length;
            document.getElementById('edge-count').innerText = links.length;
        })
        .catch(err => console.error("Error loading graph:", err));
}

// Search
document.getElementById('search-btn').addEventListener('click', () => {
    const query = document.getElementById('search-input').value;
    if (!query) return;

    fetch(`/search?query=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(data => {
            displayResults(data.results);
            highlightNodes(data.results);
            getSuggestions(data.results);
        });
});

function displayResults(results) {
    const container = document.getElementById('results-container');
    container.innerHTML = '';

    if (!results || results.length === 0) {
        container.innerHTML = '<div class="placeholder-text">No results found.</div>';
        return;
    }

    results.forEach(res => {
        const div = document.createElement('div');
        div.className = 'result-item';
        div.innerHTML = `
            <div style="color: var(--neon-blue); font-weight: bold;">${res.mode.toUpperCase()} MATCH</div>
            <div style="font-size: 14px; margin-top: 5px;">${res.text}</div>
            <div style="font-size: 10px; color: #666; margin-top: 5px;">Score: ${res.score.toFixed(3)}</div>
        `;
        div.style.padding = '10px';
        div.style.borderBottom = '1px solid #333';
        container.appendChild(div);
    });
}

function highlightNodes(results) {
    // Reset colors
    graphData.nodes.forEach(n => n.color = '#58a6ff');

    // Highlight matched
    results.forEach(res => {
        // Simple matching logic: if node ID is in result CID
        const match = graphData.nodes.find(n => n.id === res.cid || n.name === res.cid);
        if (match) {
            match.color = '#bc8cff'; // Purple
        }
    });

    Graph.graphData(graphData);
}

// Suggestions
function getSuggestions(results) {
    // This would typically call the predictive suggestion endpoint
    // For now, let's assume we pass the query or IDs
    // We send the 'cid's of the results
    const cids = results.map(r => r.cid).join(',');

    fetch(`/suggest?cids=${cids}`)
        .then(res => res.json())
        .then(suggestions => {
            const box = document.getElementById('suggestions');
            box.innerHTML = '';
            box.classList.remove('hidden');

            suggestions.forEach(s => {
                const div = document.createElement('div');
                div.className = 'suggestion-item';
                div.innerText = s;
                div.onclick = () => {
                    document.getElementById('search-input').value = s; // Or handle as partial query
                    // Optionally trigger search
                };
                box.appendChild(div);
            });
        });
}


// Analogy
document.getElementById('analogy-btn').addEventListener('click', () => {
    const a = document.getElementById('analogy-a').value;
    const b = document.getElementById('analogy-b').value;
    const c = document.getElementById('analogy-c').value;

    fetch(`/analogy?a=${a}&b=${b}&c=${c}`)
        .then(res => res.json())
        .then(data => {
            const out = document.getElementById('analogy-result');
            if (data.result) {
                out.innerText = `= ${data.result} (Score: ${data.score.toFixed(2)})`;
            } else {
                out.innerText = "No analogy found.";
            }
        });
});

// Podcast
document.getElementById('podcast-btn').addEventListener('click', () => {
    const topic = document.getElementById('podcast-topic').value;

    fetch(`/podcast?topic=${encodeURIComponent(topic)}`)
        .then(res => res.json())
        .then(data => {
            const player = document.getElementById('podcast-player');
            const content = document.getElementById('podcast-content');
            content.innerHTML = '';

            data.script.forEach(line => {
                const p = document.createElement('div');
                p.className = 'script-line';
                p.innerHTML = `<span class="speaker-label">${line.speaker}:</span> ${line.text}`;
                content.appendChild(p);
            });

            player.classList.remove('hidden');
        });
});

document.getElementById('close-podcast').addEventListener('click', () => {
    document.getElementById('podcast-player').classList.add('hidden');
});


// Init
initGraph();
