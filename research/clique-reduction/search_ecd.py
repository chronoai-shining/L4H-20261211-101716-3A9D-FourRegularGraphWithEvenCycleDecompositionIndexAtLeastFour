"""Search 4-regular graphs formed by intersecting a collection of even cycles."""

import argparse
import itertools
import json
import random
from collections import Counter

from pysat.solvers import Cadical195


def prescribed_cycles(rng, cycle_count, order, profile):
    pairs = list(itertools.combinations(range(cycle_count), 2))
    triangles = list(itertools.combinations(range(cycle_count), 3))
    intersections = pairs.copy()
    if cycle_count % 2 == 0:
        intersections.extend((i, i + 1) for i in range(0, cycle_count, 2))
    if (order - len(intersections)) % 2:
        intersections.extend(itertools.combinations(rng.choice(triangles), 2))
    if order < len(intersections):
        raise ValueError("Order too small for this cycle count")
    preferred = rng.sample(pairs, cycle_count)
    while len(intersections) < order:
        pair = rng.choice(pairs if profile == "uniform" else preferred)
        intersections.extend([pair, pair])
    arcs = [[] for _ in range(cycle_count)]
    for vertex, (first, second) in enumerate(intersections):
        arcs[first].append(vertex)
        arcs[second].append(vertex)
    if profile == "blocked":
        for i, cycle in enumerate(arcs):
            blocks = {}
            for v in cycle:
                neighboring = next(j for j in intersections[v] if j != i)
                blocks.setdefault(neighboring, []).append(v)
            blocks = list(blocks.values())
            rng.shuffle(blocks)
            for block in blocks:
                rng.shuffle(block)
            cycle[:] = [v for block in blocks for v in block]
    else:
        for cycle in arcs:
            rng.shuffle(cycle)
    return arcs


def edges_from_cycles(cycles):
    return [tuple(sorted((u, v))) for cycle in cycles
            for u, v in zip(cycle, cycle[1:] + cycle[:1])]


def three_color_formula(edges, order):
    # A color class consists of a pair of shades that alternate on its cycles.
    # Each vertex uses four different shades and omits one whole shade pair.
    shades = [[6 * e + i + 1 for i in range(6)] for e in range(len(edges))]
    omitted = [[6 * len(edges) + 3 * v + i + 1 for i in range(3)] for v in range(order)]
    incidence = [[] for _ in range(order)]
    for i, (u, v) in enumerate(edges):
        incidence[u].append(i)
        incidence[v].append(i)
    clauses = []
    for row in shades + omitted:
        clauses.append(row)
        clauses.extend([-a, -b] for a, b in itertools.combinations(row, 2))
    for v, edge_indices in enumerate(incidence):
        assert len(edge_indices) == 4
        for edge in edge_indices:
            for shade, var in enumerate(shades[edge]):
                clauses.append([-var, -omitted[v][shade // 2]])
        for a, b in itertools.combinations(edge_indices, 2):
            for shade in range(6):
                clauses.append([-shades[a][shade], -shades[b][shade]])
    clauses.append([shades[0][0]])
    return clauses, incidence, shades


def check_model(model, incidence, shades):
    selected = {var for var in model if var > 0}
    assignments = [next(i for i, var in enumerate(row) if var in selected) for row in shades]
    for row in incidence:
        used = {assignments[e] for e in row}
        assert len(used) == 4
        assert all((shade ^ 1) in used for shade in used)


def search(seed, trials, max_order, simple_only):
    rng = random.Random(seed)
    counts = Counter()
    checked = 0
    for i in range(trials):
        cycle_count = rng.choice([4, 4, 4, 5, 6])
        order = rng.randrange(21, max_order + 1)
        profile = rng.choice(["uniform", "concentrated", "blocked"])
        cycles = prescribed_cycles(rng, cycle_count, order, profile)
        edges = edges_from_cycles(cycles)
        simple = len(edges) == len(set(edges))
        if simple_only and not simple:
            continue
        clauses, incidence, shades = three_color_formula(edges, order)
        with Cadical195(bootstrap_with=clauses) as solver:
            if not solver.solve():
                return {"witness": {"order": order, "cycles": cycles, "edges": edges,
                                    "simple": simple, "trial": i, "profile": profile},
                        "checked": checked}
            check_model(solver.get_model(), incidence, shades)
        counts[f"{profile}/{'simple' if simple else 'multi'}"] += 1
        checked += 1
        if checked % 2000 == 0:
            print(f"Checked {checked} graphs", flush=True)
    return {"seed": seed, "trials": trials, "max_order": max_order, "checked": checked,
            "counts": counts, "witness": None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261224)
    parser.add_argument("--trials", type=int, default=12000)
    parser.add_argument("--max-order", type=int, default=40)
    parser.add_argument("--simple-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(search(args.seed, args.trials, args.max_order, args.simple_only), indent=2))
