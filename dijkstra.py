import heapq

g1 = {'S': [('A', 3), ('B', 2)], 'A': [('D', 5), ('B', 4)], 'B': [('A', 2)], 'C': [('A', 2), ('Z', 6)], 'D': [('C', 5), ('Z', 1)], 'Z': []}
g2 =  {'S': [('Z', 1), ('A', 6)], 'A': [('D', 2), ('C', 3), ('Z', 4)], 'B': [('C', 6), ('A', 6)], 'C': [('D', 1)], 'D': [('B', 1)], 'Z': []}
g3 =  {'S': [('A', 4)], 'A': [('B', 1), ('D', 3)], 'B': [('Z', 2), ('C', 3)], 'C': [('A', 1)], 'D': [('Z', 1)], 'Z': []}
g0 = {
    "S": [("C", 6), ("A", 3), ("B", 4)],
    "C": [("D", 2), ("B", 2)],
    "B": [("C", 1)],
    "D": [("S", 3), ("T", 7)],
    "A": [("B", 2), ("T", 12)],
    "T": []
}


def dijkstra(G, s="S", z="Z"):
    dist = {node: float("inf") for node in G}
    dist[s] = 0

    prev = {node: None for node in G}

    pq = []
    heapq.heappush(pq, (0, s))

    while pq:
        current_dist, u = heapq.heappop(pq)

        if current_dist > dist[u]:
            continue

        for v, weight in G[u]:
            new_dist = current_dist + weight

            if new_dist < dist[v]:
                prev[v] = u
                dist[v] = new_dist
                heapq.heappush(pq, (new_dist, v))

    return dist, prev


def reconstruct_path(prev, s="S", z="Z"):
    path = []
    node = z
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    if path[0] != s:
        return []  # no path exists
    return path


def dijkstra_steps(G, s="S", z="Z"):
    """Run Dijkstra and record every event for step-by-step visualization.

    Returns (steps, dist, prev).
    Each step is a dict with keys:
      type        – "init" | "visit" | "check_edge" | "relax" | "done"
      node/from/to – relevant node(s)
      dist        – snapshot of distances (inf replaced by None)
      visited     – list of already-settled nodes
      frontier    – list of nodes currently in the priority queue
      current     – node being processed (None if n/a)
      description – human-readable string
    """

    def _snap(dist):
        return {k: (None if v == float("inf") else v) for k, v in dist.items()}

    dist = {node: float("inf") for node in G}
    dist[s] = 0
    prev = {node: None for node in G}
    visited = set()
    frontier = {s}          # nodes currently in the pq (not yet settled)

    pq = []
    heapq.heappush(pq, (0, s))

    steps = []

    steps.append({
        "type": "init",
        "current": None,
        "dist": _snap(dist),
        "visited": [],
        "frontier": [s],
        "description": f"Initialise: dist[{s}] = 0, all others = ∞",
    })

    while pq:
        current_dist, u = heapq.heappop(pq)

        if u in visited:
            continue

        visited.add(u)
        frontier.discard(u)

        steps.append({
            "type": "visit",
            "node": u,
            "current": u,
            "dist": _snap(dist),
            "visited": list(visited),
            "frontier": list(frontier),
            "description": f"Settle node {u}  (dist = {current_dist})",
        })

        for v, weight in G[u]:
            new_dist = current_dist + weight
            old_str = "∞" if dist[v] == float("inf") else str(dist[v])

            steps.append({
                "type": "check_edge",
                "from": u,
                "to": v,
                "weight": weight,
                "new_dist": new_dist,
                "improved": new_dist < dist[v],
                "current": u,
                "dist": _snap(dist),
                "visited": list(visited),
                "frontier": list(frontier),
                "description": (
                    f"Check {u} → {v}  ({current_dist} + {weight} = {new_dist}"
                    f" {'< ' + old_str + ' ✓ relax' if new_dist < dist[v] else '≥ ' + old_str + ' skip'})"
                ),
            })

            if new_dist < dist[v]:
                prev[v] = u
                dist[v] = new_dist
                if v not in visited:
                    heapq.heappush(pq, (new_dist, v))
                    frontier.add(v)

                steps.append({
                    "type": "relax",
                    "from": u,
                    "to": v,
                    "weight": weight,
                    "new_dist": new_dist,
                    "current": u,
                    "dist": _snap(dist),
                    "visited": list(visited),
                    "frontier": list(frontier),
                    "description": f"Relax: dist[{v}] ← {new_dist}  (via {u})",
                })

    # Reconstruct path
    path_nodes, path_edges = [], []
    node = z
    while node is not None:
        path_nodes.append(node)
        node = prev[node]
    path_nodes.reverse()
    if path_nodes and path_nodes[0] == s:
        path_edges = [[path_nodes[i], path_nodes[i + 1]] for i in range(len(path_nodes) - 1)]
    else:
        path_nodes = []

    final_dist = dist[z]
    steps.append({
        "type": "done",
        "path_nodes": path_nodes,
        "path_edges": path_edges,
        "current": None,
        "dist": _snap(dist),
        "visited": list(visited),
        "frontier": [],
        "description": (
            f"Done!  Shortest path: {' → '.join(path_nodes)}  (cost = {final_dist})"
            if path_nodes else f"Done!  No path from {s} to {z}."
        ),
    })

    return steps, dist, prev


