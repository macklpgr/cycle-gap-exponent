/- The exponent of the second-cycle gap, v2.  Lean 4 with Std.

   The paper supplies the circuits, period list and physical joins.
   Below we check the iteration and copy bound (Lemma 3), an index
   argument for the middle join (Lemma 4) and constants (Lemma 5).
   Copy numbers in coverage are zero based.
-/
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

def copies : List Nat → Nat
  | [] => 1
  | t :: ts => t * copies ts

theorem cube (ts : List Nat) (size : ts.sum ≤ 9) :
    copies ts ^ 3 ≤ 3 ^ ts.sum := by
  induction ts with
  | nil => decide
  | cons t ts ih =>
    rw [List.sum_cons] at size
    have small : ∀ i : Fin 10, i.val ^ 3 ≤ 3 ^ i.val := by decide
    rw [copies, Nat.mul_pow, List.sum_cons, Nat.pow_add]
    exact Nat.mul_le_mul (small ⟨t, by omega⟩) (ih (by omega))

theorem factor {t : Nat} {ts : List Nat} (ht : t ∈ ts) :
    ∃ n, copies ts = t * n := by
  induction ts with
  | nil => simp at ht
  | cons u ts ih =>
    rcases List.mem_cons.mp ht with h | h
    · subst u
      exact ⟨copies ts, rfl⟩
    · obtain ⟨n, hn⟩ := ih h
      exact ⟨u * n, by rw [copies, hn, Nat.mul_left_comm]⟩

/-- A positive list of circuit lengths with total at most nine.
    Each group returns after one of those lengths. -/
theorem repeatBound (ts : List Nat) (size : ts.sum ≤ 9)
    (positive : ∀ t ∈ ts, 0 < t)
    (period : ∀ x, ∃ t ∈ ts, walk rho t x = x) :
    0 < copies ts ∧ copies ts ≤ 27 ∧ ∀ x, walk rho (copies ts) x = x := by
  have pos : ∀ us : List Nat, (∀ t ∈ us, 0 < t) → 0 < copies us := by
    intro us
    induction us with
    | nil => intro _; decide
    | cons u us ih =>
      intro hp
      exact Nat.mul_pos (hp u (by simp)) (ih (fun v hv => hp v (by simp [hv])))
  refine ⟨pos ts positive, ?_, ?_⟩
  · apply Decidable.byContradiction
    intro h
    have bad := Nat.pow_le_pow_left (show 28 ≤ copies ts by omega) 3
    have top := Nat.pow_le_pow_right (show 0 < 3 by decide) size
    have absurd := Nat.le_trans bad (Nat.le_trans (cube ts size) top)
    exact (by decide : ¬ (28:Nat) ^ 3 ≤ 3 ^ 9) absurd
  · intro x
    obtain ⟨t, ht, h⟩ := period x
    obtain ⟨n, hn⟩ := factor ht
    rw [hn]
    clear hn
    induction n with
    | zero => rfl
    | succ n ih => rw [Nat.mul_succ, append, ih, h]

section
variable (m : Nat) (closed : ∀ i, walk rho m i = i)
include closed

theorem cancel (j : Nat) (h : j ≤ m) (x : α) :
    walk rho (m-j) (walk rho j x) = x := by
  rw [← append, Nat.add_sub_of_le h, closed]

/-- Every departing group in every copy has exactly one starting group. -/
theorem coverage (j : Fin m) (x : α) :
    ∃ i, walk rho j.val i = x ∧ ∀ k, walk rho j.val k = x → k = i := by
  have h := Nat.le_of_lt j.isLt
  refine ⟨walk rho (m-j.val) x, ?_, ?_⟩
  · rw [← append, Nat.sub_add_cancel h, closed]
  · intro k hk
    rw [← hk, cancel rho m closed j.val h k]

/-- False is left and true is right. A plus group has arrival on the
    right. The relation between outer ends is undirected. -/
theorem outer (plus : α → Bool) (linked : α × Bool → α × Bool → Prop)
    (reverse : ∀ u v, linked u v → linked v u)
    (paths : ∀ i, linked (i, !(plus i)) (walk rho m i, plus (walk rho m i)))
    (i : α) : linked (i, false) (i, true) := by
  have h := paths i
  rw [closed] at h
  cases e : plus i with
  | false => rw [e] at h; exact reverse _ _ h
  | true => rw [e] at h; exact h
end
end Repetition

namespace Middle

/-- Positions of consecutive chord tails along a directed strand.
    After a chord from position b < t, the join stays strictly before t
    if b+1 < t, and stays at t if b+1 = t. Thus the next tail is ≤ t.
    A strand ending beyond t has its last tail at least t. -/
theorem passage (pos : Nat → Nat) (t n : Nat)
    (start : pos 0 < t) (finish : t ≤ pos n)
    (step : ∀ i, i < n → pos i < t → pos (i+1) ≤ t) :
    ∃ i, 0 < i ∧ i ≤ n ∧ pos i = t := by
  induction n with
  | zero => omega
  | succ n ih =>
    by_cases h : t ≤ pos n
    · obtain ⟨i, h1, h2, h3⟩ := ih h (fun j hj => step j (by omega))
      exact ⟨i, h1, by omega, h3⟩
    · have b := step n (by omega) (by omega)
      exact ⟨n+1, by omega, by omega, by omega⟩
end Middle

namespace Grid

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, j+1 => choose n j + choose n (j+1)

def pairings : Nat → Nat
  | 0 => 1
  | j+1 => (2*j+1) * pairings j

/-- Numerical evaluation of the nonempty-subset sum in Lemma 5. -/
def records : Nat :=
  ((List.range 9).map (fun j => choose 9 (j+1) * pairings (j+1))).sum

theorem constants : records = 58574367 ∧ records < 2^26 ∧
    4 * 2^26 * 9 * 27 < 2^36 ∧ 3 * 2^36 ≤ 2^38 := by decide

theorem twoBranches (a : Nat) : 4^(2*a) ≤ 2^a * 3^(2*a) := by
  rw [Nat.pow_mul, Nat.pow_mul, ← Nat.mul_pow]
  exact Nat.pow_le_pow_left (by decide) a

end Grid

#print axioms Repetition.append
#print axioms Repetition.cube
#print axioms Repetition.factor
#print axioms Repetition.repeatBound
#print axioms Repetition.cancel
#print axioms Repetition.coverage
#print axioms Repetition.outer
#print axioms Middle.passage
#print axioms Grid.constants
#print axioms Grid.twoBranches
