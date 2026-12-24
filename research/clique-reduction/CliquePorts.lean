import Mathlib

namespace EvenCycleSearch

/-- The two shades of a class have consecutive indices. -/
def opposite (shade : Fin 6) : Fin 6 :=
  ⟨if shade.val % 2 = 0 then shade.val + 1 else shade.val - 1, by
    have bound := shade.isLt
    split <;> omega⟩

/-- At a degree-four vertex, the two encodings of paired shades agree. -/
theorem missing_class_iff_paired :
    ∀ used : Finset (Fin 6), used.card = 4 →
      ((∃ i : Fin 3, ∀ j ∈ used, j.val / 2 ≠ i.val) ↔
        (∀ j ∈ used, opposite j ∈ used)) := by
  decide +kernel

-- A link is encoded by its two ordered end labels and its copy number.
abbrev Link := ℕ × ℕ × ℕ

def clique : List Link :=
  [(0, 1, 0), (0, 2, 0), (0, 3, 0), (1, 2, 0), (1, 3, 0), (2, 3, 0)]

/-- A two-port clique splits into a three-edge passage and a four-cycle. -/
theorem two_port_edge_partition :
    List.Perm ((2, 3, 1) :: clique)
      ([(0, 2, 0), (2, 3, 1), (1, 3, 0)] ++
        [(0, 3, 0), (2, 3, 0), (1, 2, 0), (0, 1, 0)]) := by
  decide +kernel

/-- A closed clique with two opposite edges doubled has two even cycles. -/
theorem closed_clique_edge_partition :
    List.Perm ((0, 1, 1) :: (2, 3, 1) :: clique)
      ([(0, 1, 0), (1, 3, 0), (2, 3, 0), (0, 2, 0)] ++
        [(0, 1, 1), (1, 2, 0), (2, 3, 1), (0, 3, 0)]) := by
  decide +kernel

end EvenCycleSearch
