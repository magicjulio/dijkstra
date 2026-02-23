from __future__ import annotations

from random import choices, randint, seed as set_seed
from typing import Dict, List, Optional, Tuple

# Intermediate node labels (no S or Z)
INTERMEDIATE = "ABCDEFGHIJKLMN"

Graph = Dict[str, List[Tuple[str, int]]]


def create_graph(n: int = 6, *, seed: Optional[int] = None) -> Graph:
    """Create a random weighted directed graph with a fixed source 'S' and sink 'Z'.

    'S' is the source: it has no incoming edges.
    'Z' is the sink: it has no outgoing edges.
    n is the total number of nodes (including S and Z), so n >= 2.

    Returns a dict mapping each node to a list of (dst, weight) edges.
    """

    if n < 3:
        raise ValueError("n must be >= 3 (S, at least A, and Z)")
    if n - 2 > len(INTERMEDIATE):
        raise ValueError(f"n must be <= {len(INTERMEDIATE) + 2}")

    if seed is not None:
        set_seed(seed)

    intermediate = list(INTERMEDIATE[: n - 2])
    nodes: List[str] = ["S"] + intermediate + ["Z"]

    graph: Graph = {node: [] for node in nodes}
    in_degree: Dict[str, int] = {node: 0 for node in nodes}

    def valid_dsts(src: str) -> List[str]:
        # Never point back to S (keep it a pure source); Z cannot send edges (handled below)
        return [node for node in nodes if node != src and node != "S"]

    def dst_weights(candidates: List[str]) -> List[float]:
        w = []
        for node in candidates:
            if in_degree[node] == 0:
                w.append(10.0)
            elif in_degree[node] == 1:
                w.append(6.0)
            elif in_degree[node] == 2:
                w.append(1.0)
            else:
                w.append(0.5)
        return w

    for src in nodes:
        if src == "Z":
            continue  # sink: no outgoing edges

        candidates = valid_dsts(src)
        seen: set = set()
        edges: List[Tuple[str, int]] = []

        out_degree = choices([1, 2, 3], weights=[4, 4, 1])[0]
        out_degree = min(out_degree, len(candidates))

        for _ in range(out_degree):
            remaining = [c for c in candidates if c not in seen]
            if not remaining:
                break
            w = dst_weights(remaining)
            dst = choices(remaining, weights=w)[0]
            seen.add(dst)
            in_degree[dst] += 1
            edges.append((dst, randint(1, n)))

        graph[src] = edges

    # Guarantee Z has at least one incoming edge
    if in_degree["Z"] == 0:
        eligible = [
            src
            for src in nodes
            if src != "Z" and all(dst != "Z" for dst, _ in graph[src])
        ]
        if eligible:
            src = choices(eligible)[0]
            graph[src].append(("Z", randint(1, n)))
            in_degree["Z"] += 1

    return graph


if __name__ == "__main__":
    g = create_graph(n=6)
    print(g)