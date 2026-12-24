"""Reduce intact four-cliques before solving a bounded even-cycle instance."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

from pysat.solvers import Cadical195

from near_obstructions import full_formula
from search_ecd import check_model, three_color_formula


def pairing(a, b, c, d):
    return tuple(sorted((tuple(sorted((a, b))), tuple(sorted((c, d))))))


@lru_cache(maxsize=100000)
def classify(graph, blocks):
    """Return 0 for no ecd, 3 for a 3-ecd, and 4 for a finite index above 3."""
    if any(a == b for a, b in graph):
        return 0
    if not graph:
        return 3
    edges = Counter(graph)
    for block in blocks:
        clique_edges = list(combinations(block, 2))
        if not all(edges[edge] >= 1 for edge in clique_edges):
            continue
        block_members = set(block)
        remaining_blocks = tuple(other for other in blocks if other != block)
        outside = []
        ports = []
        extra = edges.copy()
        extra.subtract(clique_edges)
        for (a, b), count in extra.items():
            if a not in block_members and b not in block_members:
                outside.extend([(a, b)] * count)
            elif a not in block_members:
                ports.extend([a] * count)
            elif b not in block_members:
                ports.extend([b] * count)
        if len(ports) == 0:
            choices = [()]
        elif len(ports) == 2:
            choices = [(tuple(sorted(ports)),)]
        else:
            a, b, c, d = ports
            choices = set([pairing(a, b, c, d), pairing(a, c, b, d), pairing(a, d, b, c)])
        best = 0
        for added in choices:
            result = classify(tuple(sorted(outside + list(added))), remaining_blocks)
            if result == 3:
                return 3
            best = max(result, best)
        return best

    vertices = sorted({vertex for edge in graph for vertex in edge})
    labels = {vertex: i for i, vertex in enumerate(vertices)}
    graph = [(labels[a], labels[b]) for a, b in graph]
    order = len(labels)
    clauses, incidence, shades = three_color_formula(graph, order)
    with Cadical195(bootstrap_with=clauses) as solver:
        if solver.solve():
            check_model(solver.get_model(), incidence, shades)
            return 3
    bound = max(k for k in range(1, order + 1) if k * (k // 2) <= order)
    if bound < 4:
        return 0
    clauses, incidence, shades = full_formula(graph, order, bound)
    with Cadical195(bootstrap_with=clauses) as solver:
        if solver.solve():
            check_model(solver.get_model(), incidence, shades)
            return 4
    return 0


if __name__ == "__main__":
    import argparse
    import json
    import random
    from near_obstructions import near_known_obstruction, switch_edges

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=12000)
    parser.add_argument("--seed", type=int, default=41240)
    parser.add_argument("--min-switches", type=int, default=1)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    counts = Counter()
    witness = None
    for trial in range(args.trials):
        size = rng.randint(6, 14)
        edges, order = near_known_obstruction(size, rng)
        switches = rng.randint(args.min_switches, 5)
        switch_edges(edges, switches, rng)
        blocks = tuple(tuple(range(4 * i + 1, 4 * i + 5)) for i in range(size - 1))
        result = classify(tuple(sorted(edges)), blocks)
        counts[f"{switches}/{result}"] += 1
        if result == 4:
            witness = {"trial": trial, "switches": switches, "order": order, "edges": sorted(edges)}
            break
        if (trial + 1) % 1000 == 0:
            print(f"Checked {trial + 1} graphs", flush=True)
    print(json.dumps({"trials": args.trials, "seed": args.seed, "min_switches": args.min_switches,
                      "counts": counts, "witness": witness}, indent=2))
