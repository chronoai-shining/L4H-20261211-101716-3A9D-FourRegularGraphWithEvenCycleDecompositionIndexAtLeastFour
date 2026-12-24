"""Compare the clique reductions against direct paired-shade encodings."""

from collections import Counter
import random

from pysat.solvers import Cadical195

from near_obstructions import full_formula, near_known_obstruction, switch_edges
from reduce_cliques import classify
from search_ecd import check_model


def direct_decision(graph, order):
    bound = max(k for k in range(1, order + 1) if k * (k // 2) <= order)
    for palette in [3, bound]:
        clauses, incidence, shades = full_formula(graph, order, palette)
        with Cadical195(bootstrap_with=clauses) as solver:
            if solver.solve():
                check_model(solver.get_model(), incidence, shades)
                return 3 if palette == 3 else 4
    return 0


if __name__ == "__main__":
    rng = random.Random(42127)
    counts = Counter()
    for i in range(64):
        size = rng.choice([3, 4, 5])
        edges, order = near_known_obstruction(size, rng)
        switch_edges(edges, rng.randint(0, 3), rng)
        graph = tuple(sorted(edges))
        blocks = tuple(tuple(range(4 * j + 1, 4 * j + 5)) for j in range(size - 1))
        reduced = classify(graph, blocks)
        direct = direct_decision(graph, order)
        assert direct == reduced, (i, graph, direct, reduced)
        counts[direct] += 1
    print(dict(counts))
