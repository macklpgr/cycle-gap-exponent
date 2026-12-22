/- The permutation part of the repetition lemma. Group labels have
   arbitrary type. In one copy the matching advances the label by rho.
   The join preserves this label and advances the copy number. -/
import Std
namespace Repetition
variable {α : Type} (rho : α → α)
def walk : Nat → α → α
  | 0, i => i
  | j+1, i => rho (walk j i)
theorem append (a b : Nat) (i : α) :
    walk rho (a + b) i = walk rho b (walk rho a i) := by
  induction b with
  | zero => rfl
  | succ b ih => exact congrArg rho ih
variable (p : Nat) (closed : ∀ i, walk rho p i = i)
include closed
theorem cancel (j : Nat) (h : j ≤ p) (x : α) :
    walk rho (p-j) (walk rho j x) = x := by
  rw [← append, Nat.add_sub_of_le h, closed]
/-- Each group in every layer belongs to exactly one starting path. -/
theorem coverage (j : Fin p) (x : α) :
    ∃ i, walk rho j.val i = x ∧ ∀ k, walk rho j.val k = x → k = i := by
  have h := Nat.le_of_lt j.isLt
  refine ⟨walk rho (p-j.val) x, ?_, ?_⟩
  · rw [← append, Nat.sub_add_cancel h, closed]
  · intro k hk
    rw [← hk, cancel rho p closed j.val h k]
/-- Closing each layer path by the outer arc advances by the outer successor. -/
theorem outer (next : α → α) (i : α) :
    next (walk rho p i) = next i := by rw [closed]
end Repetition
#print axioms Repetition.append
#print axioms Repetition.cancel
#print axioms Repetition.coverage
#print axioms Repetition.outer
