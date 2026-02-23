import json

from pyvis.network import Network
from graph import create_graph
from dijkstra import dijkstra_steps


# ---------------------------------------------------------------------------
# Animated Dijkstra visualiser
# ---------------------------------------------------------------------------

def visualize_with_dijkstra(graph, source="S", target="Z", output="graph.html"):
    """Generate an HTML page that lets the user step through Dijkstra's
    algorithm interactively on top of the vis.js network graph."""

    steps, _, _ = dijkstra_steps(graph, s=source, z=target)

    # Build the base graph HTML with pyvis (same settings as plain visualize)
    net = Network(
        height="100vh",
        width="100%",
        directed=True,
        bgcolor="#1a1a2e",
        font_color="white",
    )
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=150, damping=0.02)

    all_nodes = set(graph.keys())
    for neighbors in graph.values():
        for dst, _ in neighbors:
            all_nodes.add(dst)

    for node in sorted(all_nodes):
        net.add_node(node, label=node, size=25, font={"size": 18, "face": "arial"})

    for src, edges in graph.items():
        for dst, weight in edges:
            net.add_edge(
                src, dst,
                label=str(weight),
                arrows="to",
                width=2,
                font={"size": 18, "align": "middle"},
                color={"color": "#76b2fe", "highlight": "#ff5c5c"},
            )

    net.save_graph(output)

    # ---------- patch base background ----------
    with open(output, "r") as f:
        html = f.read()
    html = html.replace(
        "</head>",
        "<style>body,html{background-color:#1a1a2e;margin:0;padding:0;height:100%;overflow:hidden;}</style>\n</head>",
        1,
    )

    # ---------- build the injection block ----------
    steps_json = json.dumps(steps)

    injection = f"""
<!-- ===== Dijkstra step-by-step overlay ===== -->
<style>
  #dijk-panel {{
    position: fixed;
    top: 12px;
    left: 12px;
    z-index: 1000;
    background: rgba(16,18,40,0.93);
    border: 1px solid #3a3a6e;
    border-radius: 10px;
    padding: 14px 18px;
    color: #e0e0ff;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    width: 310px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.6);
    user-select: none;
  }}
  #dijk-panel h3 {{
    margin: 0 0 10px;
    font-size: 15px;
    color: #90caf9;
    letter-spacing: 1px;
    text-align: center;
  }}
  #dijk-desc {{
    min-height: 38px;
    background: #0d0f1e;
    border-radius: 6px;
    padding: 7px 10px;
    margin-bottom: 10px;
    font-size: 12px;
    line-height: 1.5;
    color: #ffd54f;
    word-break: break-word;
  }}
  #dijk-btns {{
    display: flex;
    gap: 6px;
    margin-bottom: 10px;
    justify-content: center;
  }}
  #dijk-btns button {{
    flex: 1;
    padding: 6px 4px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
    font-weight: bold;
    transition: background 0.15s;
  }}
  #btn-reset  {{ background:#37474f; color:#cfd8dc; }}
  #btn-prev   {{ background:#1565c0; color:#fff; }}
  #btn-play   {{ background:#2e7d32; color:#fff; }}
  #btn-next   {{ background:#1565c0; color:#fff; }}
  #btn-reset:hover  {{ background:#546e7a; }}
  #btn-prev:hover   {{ background:#1976d2; }}
  #btn-play:hover   {{ background:#388e3c; }}
  #btn-next:hover   {{ background:#1976d2; }}
  #dijk-step {{
    text-align: center;
    font-size: 11px;
    color: #90a4ae;
    margin-bottom: 10px;
  }}
  /* legend */
  #dijk-legend {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px 10px;
    margin-bottom: 10px;
  }}
  .leg {{ display:flex; align-items:center; gap:5px; font-size:11px; }}
  .leg-dot {{ width:12px; height:12px; border-radius:50%; flex-shrink:0; }}
  /* distance table */
  #dijk-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
  }}
  #dijk-table th {{
    color: #90caf9;
    border-bottom: 1px solid #3a3a6e;
    padding: 3px 6px;
    text-align: left;
  }}
  #dijk-table td {{
    padding: 3px 6px;
    border-bottom: 1px solid #1e2040;
  }}
  .td-inf  {{ color: #546e7a; }}
  .td-path {{ color: #ff5252; font-weight: bold; }}
  .td-cur  {{ color: #ff9800; font-weight: bold; }}
  .td-done {{ color: #69f0ae; }}
  #speed-row {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 11px;
    color: #90a4ae;
  }}
  #speed-row input {{ flex:1; accent-color:#1976d2; }}
</style>

<div id="dijk-panel">
  <h3>Dijkstra&apos;s Algorithm</h3>
  <div id="dijk-desc">Press ▶ Play or Step ▶ to begin.</div>
  <div id="dijk-btns">
    <button id="btn-reset">⟳ Reset</button>
    <button id="btn-prev">◀ Prev</button>
    <button id="btn-play">▶ Play</button>
    <button id="btn-next">Next ▶</button>
  </div>
  <div id="dijk-step">Step — / —</div>
  <div id="speed-row">
    <span>Speed</span>
    <input type="range" id="speed-slider" min="100" max="2000" value="700" step="100">
    <span id="speed-label">700 ms</span>
  </div>
  <div id="dijk-legend">
    <div class="leg"><div class="leg-dot" style="background:#ff9800;border:2px solid #e65100"></div> Current</div>
    <div class="leg"><div class="leg-dot" style="background:#ffc107;border:2px solid #f57f17"></div> Frontier</div>
    <div class="leg"><div class="leg-dot" style="background:#4caf50;border:2px solid #1b5e20"></div> Visited</div>
    <div class="leg"><div class="leg-dot" style="background:#f44336;border:2px solid #b71c1c"></div> Path</div>
  </div>
  <table id="dijk-table">
    <thead><tr><th>Node</th><th>Distance</th><th>Via</th></tr></thead>
    <tbody id="dijk-tbody"></tbody>
  </table>
</div>

<script>
(function() {{
  // ------- wait until vis network is ready -------
  function waitForNetwork(cb) {{
    if (typeof network !== 'undefined' && network) {{
      // wait for stabilisation so layout is computed
      if (network.isStabilized === false) {{
        network.once('stabilized', cb);
      }} else {{
        cb();
      }}
    }} else {{
      setTimeout(function() {{ waitForNetwork(cb); }}, 50);
    }}
  }}

  var STEPS = {steps_json};
  var SOURCE = {json.dumps(source)};
  var TARGET = {json.dumps(target)};

  // colour palettes
  var C = {{
    nodeDefault:  {{ background:'#97c2fc', border:'#2b7ce9' }},
    nodeSource:   {{ background:'#ce93d8', border:'#7b1fa2' }},
    nodeTarget:   {{ background:'#ce93d8', border:'#7b1fa2' }},
    nodeCurrent:  {{ background:'#ff9800', border:'#e65100' }},
    nodeFrontier: {{ background:'#ffc107', border:'#f57f17' }},
    nodeVisited:  {{ background:'#4caf50', border:'#388e3c' }},
    nodePath:     {{ background:'#f44336', border:'#b71c1c' }},
    edgeDefault:  '#76b2fe',
    edgeCheck:    '#fff176',
    edgeRelax:    '#69f0ae',
    edgePath:     '#ff5252',
  }};

  var currentStep = -1;   // -1 = before init
  var playTimer   = null;
  var edgeLookup  = {{}};   // edgeLookup[from][to] = edgeId

  waitForNetwork(function() {{
    // Build edge lookup
    edges.forEach(function(e) {{
      if (!edgeLookup[e.from]) edgeLookup[e.from] = {{}};
      edgeLookup[e.from][e.to] = e.id;
    }});

    // Wire buttons
    document.getElementById('btn-reset').onclick  = doReset;
    document.getElementById('btn-prev').onclick   = doPrev;
    document.getElementById('btn-next').onclick   = doNext;
    document.getElementById('btn-play').onclick   = doPlayPause;

    var slider = document.getElementById('speed-slider');
    slider.oninput = function() {{
      document.getElementById('speed-label').textContent = slider.value + ' ms';
    }};

    renderStep(-1);   // show default graph state
  }});

  // ------- navigation helpers -------
  function doReset() {{
    stopPlay();
    renderStep(-1);
  }}
  function doPrev() {{
    stopPlay();
    if (currentStep > -1) renderStep(currentStep - 1);
  }}
  function doNext() {{
    stopPlay();
    if (currentStep < STEPS.length - 1) renderStep(currentStep + 1);
  }}
  function doPlayPause() {{
    if (playTimer) {{
      stopPlay();
    }} else {{
      var btn = document.getElementById('btn-play');
      btn.textContent = '⏸ Pause';
      btn.style.background = '#c62828';
      advance();
    }}
  }}
  function advance() {{
    if (currentStep >= STEPS.length - 1) {{ stopPlay(); return; }}
    renderStep(currentStep + 1);
    var delay = parseInt(document.getElementById('speed-slider').value, 10);
    playTimer = setTimeout(advance, delay);
  }}
  function stopPlay() {{
    if (playTimer) {{ clearTimeout(playTimer); playTimer = null; }}
    var btn = document.getElementById('btn-play');
    btn.textContent = '▶ Play';
    btn.style.background = '#2e7d32';
  }}

  // ------- core render -------
  function renderStep(idx) {{
    currentStep = idx;

    // update counter
    var total = STEPS.length;
    document.getElementById('dijk-step').textContent =
      idx === -1 ? 'Step — / ' + total : 'Step ' + (idx + 1) + ' / ' + total;

    if (idx === -1) {{
      // pristine state
      resetGraph();
      document.getElementById('dijk-desc').textContent = 'Press ▶ Play or Step ▶ to begin.';
      renderTable(null);
      return;
    }}

    var step = STEPS[idx];
    document.getElementById('dijk-desc').textContent = step.description;

    // --- node colours ---
    var nodeUpd = [];
    nodes.getIds().forEach(function(id) {{
      var col, size = 25, bw = 2;
      if (step.type === 'done' && step.path_nodes.indexOf(id) !== -1) {{
        col = C.nodePath;
        size = 30;
        bw = 3;
      }} else if (step.visited && step.visited.indexOf(id) !== -1) {{
        col = C.nodeVisited;
      }} else if (step.frontier && step.frontier.indexOf(id) !== -1) {{
        col = C.nodeFrontier;
      }} else if (id === SOURCE) {{
        col = C.nodeSource;
      }} else if (id === TARGET) {{
        col = C.nodeTarget;
      }} else {{
        col = C.nodeDefault;
      }}
      // current node on top
      if (step.current === id) {{
        col = C.nodeCurrent;
        size = 32;
        bw = 3;
      }}
      nodeUpd.push({{ id: id, color: col, size: size, borderWidth: bw }});
    }});
    nodes.update(nodeUpd);

    // --- edge colours ---
    var edgeUpd = [];
    edges.getIds().forEach(function(eid) {{
      edgeUpd.push({{ id: eid, color: {{ color: C.edgeDefault, highlight: '#ff5c5c' }}, width: 2 }});
    }});

    if (step.type === 'check_edge') {{
      var eid = (edgeLookup[step.from] || {{}})[step.to];
      if (eid !== undefined) {{
        var eu = edgeUpd.find(function(e) {{ return e.id === eid; }});
        if (eu) {{ eu.color = {{ color: C.edgeCheck }}; eu.width = 4; }}
      }}
    }}
    if (step.type === 'relax') {{
      var eid = (edgeLookup[step.from] || {{}})[step.to];
      if (eid !== undefined) {{
        var eu = edgeUpd.find(function(e) {{ return e.id === eid; }});
        if (eu) {{ eu.color = {{ color: C.edgeRelax }}; eu.width = 4; }}
      }}
    }}
    if (step.type === 'done') {{
      step.path_edges.forEach(function(pair) {{
        var eid = (edgeLookup[pair[0]] || {{}})[pair[1]];
        if (eid !== undefined) {{
          var eu = edgeUpd.find(function(e) {{ return e.id === eid; }});
          if (eu) {{ eu.color = {{ color: C.edgePath }}; eu.width = 5; }}
        }}
      }});
    }}
    edges.update(edgeUpd);

    renderTable(step);
  }}

  function resetGraph() {{
    var nodeUpd = nodes.getIds().map(function(id) {{
      var col = (id === SOURCE || id === TARGET) ? C.nodeSource : C.nodeDefault;
      return {{ id: id, color: col, size: 25, borderWidth: 2 }};
    }});
    nodes.update(nodeUpd);
    var edgeUpd = edges.getIds().map(function(eid) {{
      return {{ id: eid, color: {{ color: C.edgeDefault, highlight: '#ff5c5c' }}, width: 2 }};
    }});
    edges.update(edgeUpd);
  }}

  function renderTable(step) {{
    var tbody = document.getElementById('dijk-tbody');
    if (!step) {{ tbody.innerHTML = ''; return; }}
    var pathSet = (step.path_nodes || []);
    var rows = Object.keys(step.dist).sort().map(function(node) {{
      var d = step.dist[node];
      var dStr = d === null ? '∞' : String(d);
      var cls = d === null ? 'td-inf' :
                (step.type === 'done' && pathSet.indexOf(node) !== -1) ? 'td-path' :
                (step.current === node) ? 'td-cur' : 'td-done';
      // find prev from steps up to current
      var via = '—';
      for (var i = currentStep; i >= 0; i--) {{
        var s = STEPS[i];
        if ((s.type === 'relax' || s.type === 'visit') && s.to === node) {{
          via = s.from || '—';
          break;
        }}
        if (node === SOURCE) {{ via = '(src)'; break; }}
      }}
      if (node === SOURCE) via = '(src)';
      return '<tr><td>' + node + '</td><td class="' + cls + '">' + dStr + '</td><td>' + via + '</td></tr>';
    }});
    tbody.innerHTML = rows.join('');
  }}
}})();
</script>
"""

    # Inject before </body>
    html = html.replace("</body>", injection + "\n</body>", 1)

    with open(output, "w") as f:
        f.write(html)

    print(f"Dijkstra visualisation saved to {output}")


def visualize(graph, output="graph.html"):
    net = Network(
        height="100vh",
        width="100%",
        directed=True,
        bgcolor="#1a1a2e",
        font_color="white",
    )

    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=150, damping=0.02)

    # Collect all node names
    nodes = set(graph.keys())
    for neighbors in graph.values():
        for dst, _ in neighbors:
            nodes.add(dst)

    for node in sorted(nodes):
        net.add_node(node, label=node, size=25, font={"size": 18, "face": "arial"})

    for src, edges in graph.items():
        for dst, weight in edges:
            net.add_edge(
                src,
                dst,
                label=str(weight),
                arrows="to",
                width=2,
                font={"size": 30, "align": "middle"},
                color={"color": "#76b2fe", "highlight": "#ff5c5c"},
            )

    net.save_graph(output)

    # Patch the full page background to match the canvas colour
    with open(output, "r") as f:
        html = f.read()
    html = html.replace(
        "</head>",
        "<style>body, html { background-color: #1a1a2e; margin: 0; padding: 0; height: 100%; overflow: hidden; }</style>\n</head>",
        1,
    )
    with open(output, "w") as f:
        f.write(html)

    print(f"Graph saved to {output}")


if __name__ == "__main__":

    g1 = create_graph(n=16, seed=62)
    
    visualize_with_dijkstra(g1, output="big.html")
    
    
    

