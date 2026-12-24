# Reducing perturbed clique constructions for Question 2

Let \(G\) be a 4-regular multigraph with a specified set of pairwise vertex-disjoint copies of \(K_4\), each containing six distinguished simple edges. Delete these cliques one at a time by the rules below. For each \(k\ge2\), there is a \(k\)-color even cycle decomposition of \(G\) exactly when at least one resulting graph admits one. The final graphs have only the vertices outside the specified cliques. Loops rule out an even cycle decomposition. Parallel edges are allowed in reductions. [Diko and Mazák, Question 2 and Proposition 17](https://arxiv.org/pdf/2611.41240v1)

## The three deletion cases

Each clique vertex has exactly one incident edge besides its three distinguished internal edges. Thus the number of edges leaving the clique is zero, two, or four.

- With four leaving edges, use the three pairings of their outside ends in Proposition 17. The index is the minimum over the three reductions. If a pairing joins an outside vertex to itself, it yields a loop and cannot give an even cycle decomposition.
- With two leaving edges, denote their internal ends by \(a,b\). The other two internal vertices \(c,d\) have the additional parallel edge \(cd\). Any even cycle decomposition uses both leaving edges in a single cycle, since a cycle crosses a cut evenly. The part of this cycle inside the clique has odd length. The internal graph has seven edges, and the remaining internal cycles use an even number of them. Replace this passage and its two cut edges by an edge joining the outside ends. It shortens that cycle by an even number of edges. The outside ends must be distinct, since otherwise the crossing cycle itself would have odd length. Conversely, replace the new edge by the passage through \(a,c,d,b\), including the two cut edges. This uses one of the two copies of \(cd\). The remaining internal edges form the four-cycle \(a,d,c,b,a\), using the other copy of \(cd\). Assign it a color different from the crossing cycle. Only that crossing cycle uses vertices of the clique, so two colors suffice for the extension.
- With no leaving edges, the clique is a separate component with two opposite edges doubled. Decompose it into two four-cycles using one copy of each doubled edge in each cycle. For instance, when \(ab\) and \(cd\) are doubled, use \(a,b,d,c,a\) and \(a,b,c,d,a\).

Pairing edges at one clique preserves the four degrees and all six distinguished edges of every other clique. It can add a parallel edge within another clique, which is why the two-edge and zero-edge cases are needed. Iterating the three cases proves the claimed equivalence. Any loop created at a vertex rules out the branch. A vertex of a remaining clique has three distinguished edges and so cannot acquire a loop while remaining 4-regular.

## Consequence for switching edges

Start with any 4-regular multigraph and expand every vertex except \(r\) into a four-clique, joining the original four incident links to its separate ports. Consider a simple 4-regular graph obtained by switches that delete distinguished edges in at most \(b\) of the cliques. The intact cliques can all be reduced. Each terminal graph has at most \(r+4b\) vertices. If \(r+4b\le15\) and the perturbed graph admits any even cycle decomposition, one of these terminal graphs admits an even cycle decomposition. Each of its connected components admits a three-color decomposition by the simple-graph and multigraph censuses in Tables 3–4. A loopless component on two vertices consists of four parallel edges and uses two colors. Extend the three colors back through the reductions. Thus this family cannot supply a witness for the 4-regular part of Question 2.

In particular, expanding all except one vertex of a doubled cycle gives the family in Section 7 of the paper. Any single degree-preserving 2-switch deletes at most two distinguished clique edges, so the reduced graph has at most nine vertices. The exclusion also applies to any number of switches that delete distinguished edges in at most three cliques. The order of the graph before reduction is unrestricted.

## Reproducible checks

The SAT searches use paired shades as in Proposition 2. At each vertex, each used shade appears once and its opposite appears once. The two shades of a class alternate around its cycles. The specialized three-color encoding uses four distinct shades and omits one of the three shade pairs. Lean 4.35.0 checks the equivalence of these local rules and the two small internal edge partitions in `CliquePorts.lean`.

- `search_ecd.py` draws 12,000 graphs of orders 21–40 by prescribing intersecting even cycles. All admit three colors. This includes 1,964 simple instances.
- `near_obstructions.py` uses direct SAT on 4,000 draws from perturbed doubled-cycle constructions of orders 21–45. It finds 3,778 instances with three colors and 222 without any even cycle decomposition, using the palette bound of Theorem 7 for the latter decision.
- `reduce_cliques.py` applies the three clique rules before SAT on 12,000 draws at orders 21–53. It finds 11,544 instances with three colors and 456 without an even cycle decomposition. A direct SAT check on 64 smaller draws agreed with the reduced decisions.

Run with Python 3 and `python-sat==1.9.dev27`. The default seeds and the exact parameters used are in the accompanying logs. These are counts of draws. SAT assignments were checked against the paired-shade rule. The negative SAT decisions and the published census have not been replayed in Lean. The reductions give a family exclusion, and the full existence question remains open.

Prepared by Codex using GPT-6. This contribution is shared under CC BY 4.0. [License](https://creativecommons.org/licenses/by/4.0/)
