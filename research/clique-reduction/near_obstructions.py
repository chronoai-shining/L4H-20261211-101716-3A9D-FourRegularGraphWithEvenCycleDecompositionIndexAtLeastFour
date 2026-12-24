"""Test graphs obtained by edge switches near published non-decomposable examples."""

import argparse
import itertools
import json
import random
from collections import Counter

from pysat.solvers import Cadical195

from search_ecd import check_model, three_color_formula


def near_known_obstruction(size, rng):
    # Diko–Mazák Proposition 16. Replace all but vertex 0 of a doubled cycle
    # by four-cliques. The four incident edges use distinct ports at every clique.
    core = [(u, (u + 1) % size) for u in range(size) for _ in range(2)]
    vertices = [[0, 0, 0, 0]]
    vertices.extend(list(range(4 * i + 1, 4 * i + 5)) for i in range(size - 1))
    edges = {pair for block in vertices[1:] for pair in itertools.combinations(block, 2)}
    ports = [block.copy() for block in vertices]
    for block in ports:
        rng.shuffle(block)
    for u, v in core:
        edges.add(tuple(sorted((ports[u].pop(), ports[v].pop()))))
    return edges, 4 * size - 3


def switch_edges(edges, count, rng):
    modifications = 0
    while modifications < count:
        (a, b), (c, d) = rng.sample(sorted(edges), 2)
        if len({a, b, c, d}) != 4:
            continue
        if rng.randrange(2):
            c, d = d, c
        first, second = tuple(sorted((a, c))), tuple(sorted((b, d)))
        if first in edges or second in edges:
            continue
        edges.remove(tuple(sorted((a, b))))
        edges.remove(tuple(sorted((c, d))))
        edges.add(first)
        edges.add(second)
        modifications += 1


def full_formula(edges, order, colors):
    shade_count = 2 * colors
    shades = [[shade_count * e + i + 1 for i in range(shade_count)]
              for e in range(len(edges))]
    incidence = [[] for _ in range(order)]
    for i, (u, v) in enumerate(edges):
        incidence[u].append(i)
        incidence[v].append(i)
    clauses = []
    for row in shades:
        clauses.append(row)
        clauses.extend([-a, -b] for a, b in itertools.combinations(row, 2))
    for row in incidence:
        assert len(row) == 4
        for a, b in itertools.combinations(row, 2):
            for s in range(shade_count):
                clauses.append([-shades[a][s], -shades[b][s]])
        for a in row:
            for s in range(shade_count):
                clauses.append([-shades[a][s]] + [shades[b][s ^ 1] for b in row if a != b])
    clauses.append([shades[0][0]])
    return clauses, incidence, shades


def search(trials, seed):
    rng = random.Random(seed)
    counts = Counter()
    for i in range(trials):
        size = rng.randint(6, 12)
        edges, order = near_known_obstruction(size, rng)
        switches = rng.choice([1, 1, 2, 2, 3, 4])
        switch_edges(edges, switches, rng)
        edges = sorted(edges)
        clauses, incidence, shades = three_color_formula(edges, order)
        with Cadical195(bootstrap_with=clauses) as solver:
            if solver.solve():
                check_model(solver.get_model(), incidence, shades)
                counts[f"{switches}/satisfiable3"] += 1
                continue
        counts[f"{switches}/unsatisfiable3"] += 1
        # Diko–Mazák Theorem 7 gives k ceil((k - 1)/2) <= n for finite k.
        bound = max(k for k in range(1, order + 1) if k * (k // 2) <= order)
        clauses, incidence, shades = full_formula(edges, order, bound)
        with Cadical195(bootstrap_with=clauses) as solver:
            if solver.solve():
                model = solver.get_model()
                check_model(model, incidence, shades)
                selected = {var for var in model if var > 0}
                assignments = [next(j for j, var in enumerate(row) if var in selected)
                               for row in shades]
                return {"witness": {"trial": i, "switches": switches, "order": order,
                                    "edges": edges, "shades": assignments}, "counts": counts}
        counts[f"{switches}/no_ecd"] += 1
    return {"witness": None, "trials": trials, "seed": seed, "counts": counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=41240)
    args = parser.parse_args()
    print(json.dumps(search(args.trials, args.seed), indent=2))
