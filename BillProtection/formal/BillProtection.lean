/-
Qixin Miao · AI for Economics
Exact aggregation for bill protection. Lean 4.19.0, Std only.
OpenAI Codex assisted with the derivation, formalization and checks.
All amounts use a common integer tick. Natural subtraction is the positive part.
-/
import Std
set_option autoImplicit false
namespace BillProtection

-- A row contains the total debit q and the cap c per account.
structure Row where
  q : Nat
  c : Nat
  deriving Repr, DecidableEq
abbrev Data := List Row
abbrev Fees := Nat → Nat
def Ordered (a : Fees) : Prop := ∀ i j, i ≤ j → a i ≤ a j
def tail (a : Fees) : Fees := fun i => a (i+1)
def A (a : Fees) : Nat → Nat
  | 0 => 0
  | k+1 => A a k + a k

def Valid (n : Nat) (d : Data) : Prop := ∀ r ∈ d, r.q ≤ n * r.c
def F (k : Nat) : Data → Nat
  | [] => 0
  | r :: d => min r.q (k * r.c) + F k d

-- One account takes u from the current period. The remainder keeps the cap.
inductive Take : Data → Nat → Data → Prop where
  | nil : Take [] 0 []
  | step {q c u d x e} (hc : u ≤ c) (hq : u ≤ q) (t : Take d x e) :
      Take (⟨q,c⟩ :: d) (u+x) (⟨q-u,c⟩ :: e)

-- A feasible payment must exhaust every period on the last account.
inductive Pays : Nat → Fees → Data → Nat → Prop where
  | stop {a d} (h : Valid 0 d) : Pays 0 a d 0
  | next {n a d e x v} (ht : Take d x e) (hp : Pays n (tail a) e v) :
      Pays (n+1) a d ((x - a 0) + v)

def Maximum (n : Nat) (a : Fees) (d : Data) (p : Nat) : Prop :=
  Pays n a d p ∧ ∀ v, Pays n a d v → v ≤ p

theorem A_shift (a : Fees) (k : Nat) : A a (k+1) = a 0 + A (tail a) k := by
  induction k with
  | zero => simp [A]
  | succ k ih => rw [A, ih]; simp [A,tail, Nat.add_assoc]

theorem A_mono {a : Fees} (o : Ordered a) (k : Nat) : A a k ≤ A (tail a) k := by
  induction k with
  | zero => simp [A]
  | succ k ih => exact Nat.add_le_add ih (o k (k+1) (by omega))

theorem tail_ordered {a : Fees} (o : Ordered a) : Ordered (tail a) :=
  fun i j h => o (i+1) (j+1) (by omega)

theorem F_zero (d : Data) : F 0 d = 0 := by
  induction d <;> simp_all [F]

theorem take_bounds {d e : Data} {x : Nat} (ht : Take d x e) (k : Nat) :
    F k e ≤ F k d ∧ x + F k e ≤ F (k+1) d := by
  induction ht with
  | nil => simp [F]
  | @step q c u d x e hc hq t ih =>
    simp only [F, Nat.succ_mul]
    omega

-- The number k of accounts receiving a positive credit certifies an upper bound.
theorem pays_cut {n p : Nat} {a : Fees} {d : Data} (h : Pays n a d p) (o : Ordered a) :
    ∃ k, k ≤ n ∧ p + A a k ≤ F k d := by
  induction h with
  | stop => exact ⟨0, by omega, by simp [A]⟩
  | @next n a d e x v ht hp ih =>
    obtain ⟨k, hk, h⟩ := ih (tail_ordered o)
    obtain ⟨h₁,h₂⟩ := take_bounds ht k
    by_cases hx : x ≤ a 0
    · exact ⟨k, by omega, by have := A_mono o k; omega⟩
    · exact ⟨k+1, by omega, by rw [A_shift]; omega⟩

-- Fill the next account up to its cap in every period, independently.
theorem peel {n : Nat} {d : Data} (h : Valid (n+1) d) :
    ∃ x e, Take d x e ∧ Valid n e ∧ ∀ k, x + F k e = F (k+1) d := by
  induction d with
  | nil => exact ⟨0, [], .nil, by simp [Valid], by simp [F]⟩
  | cons r d ih =>
    obtain ⟨q,c⟩ := r
    simp only [Valid,List.forall_mem_cons] at h
    have hq := h.1
    rw [Nat.succ_mul] at hq
    obtain ⟨x,e,t,he,eq⟩ := ih h.2
    refine ⟨min q c + x, ⟨q - min q c,c⟩ :: e,
      .step (Nat.min_le_right _ _) (Nat.min_le_left _ _) t, ?_, ?_⟩
    · simp only [Valid,List.forall_mem_cons]
      exact ⟨by omega, he⟩
    · intro k
      have := eq k
      simp only [F,Nat.succ_mul]
      omega

theorem attainable {n : Nat} {d : Data} (h : Valid n d) (a : Fees) :
    ∃ p, Pays n a d p ∧ ∀ k, k ≤ n → F k d ≤ p + A a k := by
  induction n generalizing a d with
  | zero =>
    refine ⟨0, .stop h, ?_⟩
    intro k hk
    have : k = 0 := by omega
    simp [this,F_zero,A]
  | succ n ih =>
    obtain ⟨x,e,t,he,eq⟩ := peel h
    obtain ⟨p,hp,bd⟩ := ih he (tail a)
    refine ⟨_, .next t hp, ?_⟩
    intro k hk
    cases k with
    | zero => simp [F_zero]
    | succ j =>
      rw [A_shift, ← eq]
      have := bd j (by omega)
      omega

def Bound (n : Nat) (a : Fees) (d : Data) (p : Nat) : Prop :=
  ∀ k, k ≤ n → F k d ≤ p + A a k

theorem maximum_exists {n : Nat} {d : Data} {a : Fees} (h : Valid n d) (o : Ordered a) :
    ∃ p, Maximum n a d p := by
  obtain ⟨p,hp,bd⟩ := attainable h a
  refine ⟨p,hp,?_⟩
  intro v hv
  obtain ⟨k,hk,hv'⟩ := pays_cut hv o
  have := bd k hk
  omega

theorem maximum_bound {n p : Nat} {d : Data} {a : Fees} (h : Valid n d)
    (m : Maximum n a d p) : Bound n a d p := by
  obtain ⟨v,hv,bd⟩ := attainable h a
  intro k hk
  have := bd k hk
  have := m.2 v hv
  omega

theorem exact_formula {n p : Nat} {d : Data} {a : Fees} (h : Valid n d)
    (o : Ordered a) : Maximum n a d p ↔
      Bound n a d p ∧ ∃ k, k ≤ n ∧ F k d = p + A a k := by
  constructor
  · intro m
    have b := maximum_bound h m
    obtain ⟨k,hk,h₁⟩ := pays_cut m.1 o
    exact ⟨b,k,hk,Nat.le_antisymm (b k hk) h₁⟩
  · rintro ⟨b,k,hk,eq⟩
    obtain ⟨v,m⟩ := maximum_exists h o
    have := maximum_bound h m k hk
    obtain ⟨j,hj,hv⟩ := pays_cut m.1 o
    have := b j hj
    have : v = p := by omega
    exact this ▸ m

-- H k is the cap mass strictly above the cut k.
def H (k : Nat) : Data → Nat
  | [] => 0
  | r :: d => (if k * r.c < r.q then r.c else 0) + H k d

-- Stop at the last strict crossing, with zero as default.
def cut (a : Fees) (d : Data) : Nat → Nat
  | 0 => 0
  | k+1 => if a k < H (k+1) d then k+1 else cut a d k

theorem cut_spec (a : Fees) (d : Data) (n : Nat) :
    let j := cut a d n
    j ≤ n ∧ (∀ i, i < j → Ordered a → a i ≤ H j d) ∧
    (j < n → H (j+1) d ≤ a j) := by
  induction n with
  | zero => simp [cut]
  | succ n ih =>
    dsimp only at ih ⊢
    rw [cut]
    split
    · refine ⟨by omega, ?_, by omega⟩
      intro i hi o
      have := o i n (by omega)
      omega
    · refine ⟨by omega, ih.2.1, ?_⟩
      intro hj
      by_cases he : cut a d n = n
      · rw [he]; omega
      · exact ih.2.2 (by omega)

def add (r s : Row) : Row := ⟨r.q+s.q, r.c+s.c⟩
structure Bins where
  lo : Row
  mid : Row
  hi : Row
  deriving Repr
def rows (b : Bins) : Data := [b.lo, b.mid, b.hi]
def put (j : Nat) (r : Row) (b : Bins) : Bins :=
  if r.q ≤ j * r.c then {b with lo := add r b.lo}
  else if r.q ≤ (j+1) * r.c then {b with mid := add r b.mid}
  else {b with hi := add r b.hi}
def bins (j : Nat) : Data → Bins
  | [] => ⟨⟨0,0⟩,⟨0,0⟩,⟨0,0⟩⟩
  | r :: d => put j r (bins j d)

theorem bins_valid {n : Nat} {d : Data} (j : Nat) (v : Valid n d) :
    Valid n (rows (bins j d)) := by
  induction d with
  | nil => simp [Valid,rows,bins]
  | cons r d ih =>
    simp only [Valid,List.forall_mem_cons] at v
    have t := ih v.2
    simp [Valid,rows] at t
    rw [bins]
    unfold put
    split
    · simp [rows,Valid,add,Nat.mul_add]; omega
    · split <;> simp [rows,Valid,add,Nat.mul_add] <;> omega

theorem bins_relax (d : Data) (j k : Nat) : F k d ≤ F k (rows (bins j d)) := by
  induction d with
  | nil => simp [F]
  | cons r d ih =>
    simp only [rows,F] at ih
    rw [bins,F]
    unfold put
    split
    · simp only [rows, F, add, Nat.mul_add]; omega
    · split <;> simp only [rows, F, add, Nat.mul_add] <;> omega

-- Two supporting lines bound every possible account count, including after grouping.
theorem bin_identities (d : Data) (j : Nat) :
    let b := bins j d
    (F j d = b.lo.q + j * (b.mid.c + b.hi.c)) ∧
    (F (j+1) d = b.lo.q + b.mid.q + (j+1) * b.hi.c) ∧
    (H j d = b.mid.c + b.hi.c) ∧ (H (j+1) d = b.hi.c) := by
  induction d with
  | nil => simp [bins,F,H]
  | cons r d ih =>
    dsimp only at ih ⊢
    simp only [Nat.succ_mul,Nat.mul_add] at ih
    simp only [bins,put,F,H,add,Nat.succ_mul]
    by_cases h₁ : r.q ≤ j * r.c
    · have h₂ : r.q ≤ j * r.c + r.c := by omega
      simp only [if_pos h₁, if_neg (Nat.not_lt.mpr h₁), if_neg (Nat.not_lt.mpr h₂),
        add,Nat.mul_add]
      omega
    · by_cases h₂ : r.q ≤ j * r.c + r.c
      · simp only [if_neg h₁, if_pos h₂, if_pos (Nat.lt_of_not_ge h₁),
          if_neg (Nat.not_lt.mpr h₂), add, Nat.mul_add]
        omega
      · simp only [if_neg h₁, if_neg h₂, if_pos (Nat.lt_of_not_ge h₁),
          if_pos (Nat.lt_of_not_ge h₂), add, Nat.mul_add]
        omega

theorem lines (d : Data) (j k : Nat) :
    F k (rows (bins j d)) + j * H j d ≤ F j d + k * H j d ∧
    F k (rows (bins j d)) + (j+1) * H (j+1) d ≤ F (j+1) d + k * H (j+1) d := by
  obtain ⟨e,f,g,h⟩ := bin_identities d j
  rw [g,h,e,f]
  simp only [rows,F,Nat.mul_add]
  omega

theorem A_low (a : Fees) (k j s : Nat) (h : k ≤ j)
    (bound : ∀ i, i < j → a i ≤ s) : A a j + k*s ≤ A a k + j*s := by
  induction j with
  | zero => simp [show k = 0 by omega]
  | succ j ih =>
    by_cases e : k = j+1
    · simp only [e, Nat.le_refl]
    · have t := ih (by omega) (fun i hi => bound i (by omega))
      have := bound j (by omega)
      rw [A, Nat.succ_mul]
      omega

theorem A_high {a : Fees} (o : Ordered a) (k j s : Nat) (h : j ≤ k)
    (bound : s ≤ a j) : A a j + k*s ≤ A a k + j*s := by
  induction k with
  | zero => simp [show j = 0 by omega]
  | succ k ih =>
    by_cases e : j = k+1
    · simp only [e, Nat.le_refl]
    · have t := ih (by omega)
      have := o j k (by omega)
      rw [A, Nat.succ_mul]
      omega

theorem compress_bound {n p : Nat} {d : Data} {a : Fees}
    (o : Ordered a) (bd : Bound n a d p) :
    Bound n a (rows (bins (cut a d n) d)) p := by
  intro k hk
  let j := cut a d n
  obtain ⟨hj,lo,hi⟩ := cut_spec a d n
  change j ≤ n at hj
  obtain ⟨left,right⟩ := lines d j k
  by_cases h : k ≤ j
  · have t := A_low a k j (H j d) h (fun i hi => lo i hi o)
    have := bd j hj
    change F k (rows (bins j d)) ≤ _
    omega
  · have s : H (j+1) d ≤ a j := hi (by change j < n; omega)
    have t := A_high o k (j+1) (H (j+1) d) (by omega) (Nat.le_trans s (o j (j+1) (by omega)))
    have := bd (j+1) (by omega)
    change F k (rows (bins j d)) ≤ _
    omega

def release (n : Nat) (a : Fees) (d : Data) := rows (bins (cut a d n) d)

theorem three_totals {n : Nat} {a : Fees} {d : Data} (v : Valid n d) (o : Ordered a) :
    (release n a d).length = 3 ∧ Valid n (release n a d) ∧
    ∃ p, Maximum n a d p ∧ Maximum n a (release n a d) p := by
  obtain ⟨p,m⟩ := maximum_exists v o
  refine ⟨rfl, bins_valid _ v, p, m, (exact_formula (bins_valid _ v) o).2 ?_⟩
  obtain ⟨bd,k,hk,eq⟩ := (exact_formula v o).1 m
  have t := compress_bound o bd
  refine ⟨t, k, hk, Nat.le_antisymm (t k hk) ?_⟩
  rw [←eq]
  exact bins_relax _ _ _

-- A general report consists of nonempty blocks (empty zero-padded blocks are harmless).
-- Write the original rows in block order. F is additive and independent of their order.
def total : Data → Row
  | [] => ⟨0,0⟩
  | x::xs => add x (total xs)
def grouped (b : List Data) : Data := b.map total

theorem F_append (x y : Data) (k : Nat) : F k (x ++ y) = F k x + F k y := by
  induction x <;> simp_all [F,Nat.add_assoc]

theorem total_valid {n : Nat} {x : Data} (v : Valid n x) :
    (total x).q ≤ n * (total x).c := by
  induction x with
  | nil => simp [total]
  | cons r x ih =>
    simp only [Valid,List.forall_mem_cons] at v
    simp only [total,add,Nat.mul_add]
    exact Nat.add_le_add v.1 (ih v.2)

theorem grouped_valid {n : Nat} {b : List Data} (v : Valid n b.flatten) :
    Valid n (grouped b) := by
  intro r hr
  obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hr
  exact total_valid (fun t ht => v t (List.mem_flatten.mpr ⟨x,hx,ht⟩))

theorem block_bounds (x : Data) (k : Nat) :
    F k x ≤ (total x).q ∧ F k x ≤ k*(total x).c := by
  induction x with
  | nil => simp [F,total]
  | cons r x ih => simp only [F,total,add,Nat.mul_add]; omega

theorem grouped_relax (b : List Data) (k : Nat) :
    F k b.flatten ≤ F k (grouped b) := by
  induction b with
  | nil => simp [grouped]
  | cons x b ih =>
    have := block_bounds x k
    rw [List.flatten_cons,F_append]
    change _ ≤ min (total x).q (k*(total x).c) + F k (grouped b)
    omega

def Cross (x : Data) (k : Nat) : Prop :=
  (∃ r ∈ x, r.q < k*r.c) ∧ (∃ r ∈ x, k*r.c < r.q)

theorem strict_block {x : Data} {k : Nat} (h : Cross x k) :
    F k x < min (total x).q (k*(total x).c) := by
  have s (y : Data) :
      ((∃ r ∈ y, r.q < k*r.c) → F k y < k*(total y).c) ∧
      ((∃ r ∈ y, k*r.c < r.q) → F k y < (total y).q) := by
    induction y with
    | nil => simp
    | cons r y ih =>
      have := block_bounds y k
      simp only [F,total,add,Nat.mul_add]
      constructor
      · rintro ⟨w,hw,h₁⟩
        rcases List.mem_cons.mp hw with rfl | hw
        · omega
        · have := ih.1 ⟨w,hw,h₁⟩; omega
      · rintro ⟨w,hw,h₁⟩
        rcases List.mem_cons.mp hw with rfl | hw
        · omega
        · have := ih.2 ⟨w,hw,h₁⟩; omega
  have := (s x).1 h.1
  have := (s x).2 h.2
  omega

theorem cross_strict {b : List Data} {k : Nat} (h : ∃ x ∈ b, Cross x k) :
    F k b.flatten < F k (grouped b) := by
  induction b with
  | nil => simp at h
  | cons x b ih =>
    rw [List.flatten_cons, F_append]
    change _ < min (total x).q (k*(total x).c) + F k (grouped b)
    obtain ⟨w,hw,h⟩ := h
    rcases List.mem_cons.mp hw with rfl | hw
    · exact Nat.add_lt_add_of_lt_of_le (strict_block h) (grouped_relax _ _)
    · have := block_bounds x k
      have := ih ⟨w,hw,h⟩
      omega

-- An active cut is an obstruction to every grouping that straddles it.
theorem active_obstruction {n p w k : Nat} {a : Fees} {b : List Data}
    (v : Valid n b.flatten) (hk : k ≤ n)
    (eq : F k b.flatten = p + A a k) (cross : ∃ x ∈ b, Cross x k)
    (m : Maximum n a (grouped b) w) : p < w := by
  have := maximum_bound (grouped_valid v) m k hk
  have := cross_strict cross
  omega

-- This also verifies the key sandwich used for simultaneous contract menus.
theorem refinement {a : Fees} {n p : Nat} {d e : Data}
    (vd : Valid n d) (ve : Valid n e) (o : Ordered a) (m : Maximum n a d p)
    (h : ∀ k, k ≤ n → F k d ≤ F k e ∧ F k e ≤ F k (release n a d)) :
    Maximum n a e p := by
  obtain ⟨bd,k,hk,eq⟩ := (exact_formula vd o).1 m
  have b : Bound n a e p :=
    fun i hi => Nat.le_trans (h i hi).2 (compress_bound o bd i hi)
  exact (exact_formula ve o).2 ⟨b,k,hk,Nat.le_antisymm (b k hk) (eq ▸ (h k hk).1)⟩

-- Three accounts, each with an allowance of three. Total debits equal total allowances.
def toy : Data := [⟨0,2⟩,⟨3,2⟩,⟨6,2⟩]
def flat (x : Nat) : Fees := fun _ => x
theorem sorted_flat (x : Nat) : Ordered (flat x) := fun _ _ _ => Nat.le_refl _

theorem toy_max : Maximum 3 (flat 3) toy 1 := by
  apply (exact_formula (by simp [Valid,toy]) (sorted_flat 3)).2
  refine ⟨?_,1,by decide,by decide⟩
  intro k hk
  have : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 := by omega
  rcases this with rfl | rfl | rfl | rfl <;> decide

-- Every assignment to two labelled groups, including an unused group.
def select (a b c : Bool) : Row :=
  ⟨(if b then 3 else 0) + (if c then 6 else 0),
   (if a then 2 else 0) + (if b then 2 else 0) + (if c then 2 else 0)⟩
def pair (a b c : Bool) : Data := [select a b c,select (!a) (!b) (!c)]

theorem two_fail (a b c : Bool) :
    ∃ w, Maximum 3 (flat 3) (pair a b c) w ∧ 2 ≤ w := by
  have v : Valid 3 (pair a b c) := by
    cases a <;> cases b <;> cases c <;> simp [Valid,pair,select]
  obtain ⟨w,m⟩ := maximum_exists v (sorted_flat 3)
  refine ⟨w,m,?_⟩
  have h₁ := maximum_bound v m 1 (by decide)
  have h₂ := maximum_bound v m 2 (by decide)
  cases a <;> cases b <;> cases c <;> simp [pair,select,F,A,flat] at h₁ h₂ <;> omega

-- Alternating zero/full periods defeat any fixed limit on contiguous reporting blocks.
def alt : Nat → Data
  | 0 => []
  | r+1 => ⟨0,1⟩ :: ⟨2,1⟩ :: alt r

theorem alt_facts (r : Nat) :
    Valid 2 (alt r) ∧ F 1 (alt r) = r ∧ F 2 (alt r) = r+r := by
  induction r with
  | zero => simp [Valid,alt,F]
  | succ r ih =>
    simp only [Valid,List.forall_mem_cons,alt,F] at ih ⊢
    exact ⟨⟨by decide,by decide,ih.1⟩,by omega,by omega⟩

theorem alternating (r : Nat) : Maximum 2 (flat r) (alt r) 0 := by
  obtain ⟨v,h₁,h₂⟩ := alt_facts r
  apply (exact_formula v (sorted_flat r)).2
  refine ⟨?_,0,by decide,by simp [F_zero,A]⟩
  intro k hk
  have : k = 0 ∨ k = 1 ∨ k = 2 := by omega
  rcases this with rfl | rfl | rfl <;> simp [F_zero,A,flat,h₁,h₂]

-- Any block containing the two consecutive extremes raises the reserve.
theorem alternating_loss {r w : Nat} {b : List Data}
    (h : b.flatten = alt r) (hx : ∃ x ∈ b, Cross x 1)
    (m : Maximum 2 (flat r) (grouped b) w) : 0 < w := by
  obtain ⟨v,h₁,_⟩ := alt_facts r
  apply active_obstruction (n := 2) (k := 1) _ (by decide) _ hx m
  · rw [h]; exact v
  · simp [h,h₁,A,flat]

def zig : Bool → Data → Prop
  | _, [] => True
  | s, r::xs => r = (if s then ⟨2,1⟩ else ⟨0,1⟩) ∧ zig (!s) xs

theorem zig_alt (r : Nat) : zig false (alt r) ∧ (alt r).length = 2*r := by
  induction r with
  | zero => simp [alt,zig]
  | succ r ih => simp [alt,zig,ih.1,ih.2,Nat.mul_succ]

theorem adjacent {b : List Data} {s : Bool}
    (z : zig s b.flatten) (short : b.length < b.flatten.length) :
    ∃ x ∈ b, Cross x 1 := by
  induction b generalizing s with
  | nil => simp at short
  | cons x b ih =>
    cases x with
    | nil =>
      simp only [List.flatten_cons,List.nil_append,List.length_cons] at z short
      obtain ⟨y,h,hy⟩ := ih z (by omega)
      exact ⟨y,List.mem_cons_of_mem _ h,hy⟩
    | cons u xs =>
      cases xs with
      | nil =>
        simp only [List.flatten_cons,List.cons_append,List.nil_append,zig,List.length_cons] at z short
        obtain ⟨y,h,hy⟩ := ih z.2 (by omega)
        exact ⟨y,List.mem_cons_of_mem _ h,hy⟩
      | cons v ys =>
        refine ⟨_,List.mem_cons_self,?_⟩
        simp only [List.flatten_cons,List.cons_append,zig] at z
        rw [z.1,z.2.1]
        cases s <;> simp [Cross]

theorem chronological {r w : Nat} {b : List Data} (h : b.flatten = alt r)
    (short : b.length < 2*r) (m : Maximum 2 (flat r) (grouped b) w) :
    0 < w := by
  have := zig_alt r
  apply alternating_loss h _ m
  exact adjacent (s := false) (by rw [h]; exact this.1) (by rw [h,this.2]; exact short)

theorem flat_cost (x k : Nat) : A (flat x) k = k*x := by
  induction k with
  | zero => simp [A]
  | succ n ih => rw [A,ih,Nat.succ_mul]; rfl

-- Conditional arithmetic certificate for the 2014 public panel, cap 10 kWh.
-- One tick = EUR / 3,700,000. The three q and c values are Wh multiplied by 370.
def sample : Data :=
  [⟨1228983688 * 370,3750000 * 370⟩,⟨434287831 * 370,1310000 * 370⟩,
   ⟨18213306272 * 370,53340000 * 370⟩]

theorem sample_max :
    Maximum 370 (flat 19876577791) sample 568672235418 := by
  apply (exact_formula (by simp [Valid,sample]) (sorted_flat _)).2
  constructor
  · intro k hk
    rw [flat_cost]
    simp only [sample,F]
    by_cases h : k ≤ 331 <;> omega
  · exact ⟨332,by decide,by rw [flat_cost]; decide⟩


-- A three-point test characterizes losslessness for ANY proposed grouping.
theorem F_concave (d : Data) (k : Nat) :
    F (k+1+1) d + F k d ≤ F (k+1) d + F (k+1) d := by
  induction d with
  | nil => simp [F]
  | cons r d ih =>
    simp only [F, Nat.succ_mul]
    omega

def S (a : Fees) (d : Data) (k : Nat) : Int := (F k d : Int) - A a k

theorem descending {a : Fees} (o : Ordered a) (d : Data) (k : Nat) :
    S a d (k+1+1) - S a d (k+1) ≤ S a d (k+1) - S a d k := by
  have := F_concave d k
  have := o k (k+1) (by omega)
  simp only [S, A]
  omega

theorem slope_order {a : Fees} {i j : Nat} (o : Ordered a) (d : Data) (h : i ≤ j) :
    S a d (j+1) - S a d j ≤ S a d (i+1) - S a d i := by
  induction j with
  | zero => simp [show i = 0 by omega]
  | succ j ih =>
    by_cases he : i = j+1
    · simp [he]
    · have := ih (by omega)
      have := descending o d j
      omega

theorem local_global {a : Fees} {d : Data} {k n : Nat} (o : Ordered a)
    (lo : 0 < k → S a d (k-1) ≤ S a d k)
    (hi : k < n → S a d (k+1) ≤ S a d k)
    (i : Nat) (h : i ≤ n) : S a d i ≤ S a d k := by
  by_cases he : i ≤ k
  · have pos (j : Nat) (hj : j < k) : S a d j ≤ S a d (j+1) := by
      have := slope_order (i := j) (j := k-1) o d (by omega)
      rw [show k-1+1=k by omega] at this
      have := lo (by omega)
      omega
    clear h hi lo o
    induction k with
    | zero => simp [show i=0 by omega]
    | succ k ih =>
      by_cases ht : i = k+1
      · simp [ht]
      · exact Int.le_trans (ih (by omega) (fun j hj => pos j (by omega))) (pos k (by omega))
  · have neg (j : Nat) (hj : k ≤ j) : S a d (j+1) ≤ S a d j := by
      have := slope_order o d hj
      have := hi (by omega)
      omega
    clear h hi lo o
    induction i with
    | zero => omega
    | succ i ih =>
      by_cases ht : i = k
      · exact ht ▸ neg k (by omega)
      · exact Int.le_trans (neg i (by omega)) (ih (by omega))

theorem neighbor_test {n k p : Nat} {d : Data} {a : Fees}
    (v : Valid n d) (o : Ordered a) (hk : k ≤ n) (hit : S a d k = p) :
    Maximum n a d p ↔
    (0 < k → S a d (k-1) ≤ p) ∧ (k < n → S a d (k+1) ≤ p) := by
  constructor
  · intro m
    constructor
    · intro _
      have := maximum_bound v m (k-1) (by omega)
      unfold S
      omega
    · intro h
      have := maximum_bound v m (k+1) (by omega)
      unfold S
      omega
  · rintro ⟨lo,hi⟩
    rw [← hit] at lo hi
    apply (exact_formula v o).2
    refine ⟨?_,k,hk,by unfold S at hit; omega⟩
    intro i h
    have := local_global o lo hi i h
    unfold S at this hit
    omega

-- Explicit dependency audit for every named theorem.
#print axioms A_shift
#print axioms A_mono
#print axioms tail_ordered
#print axioms F_zero
#print axioms take_bounds
#print axioms pays_cut
#print axioms peel
#print axioms attainable
#print axioms maximum_exists
#print axioms maximum_bound
#print axioms exact_formula
#print axioms cut_spec
#print axioms bins_valid
#print axioms bins_relax
#print axioms bin_identities
#print axioms lines
#print axioms A_low
#print axioms A_high
#print axioms compress_bound
#print axioms three_totals
#print axioms F_append
#print axioms total_valid
#print axioms grouped_valid
#print axioms block_bounds
#print axioms grouped_relax
#print axioms strict_block
#print axioms cross_strict
#print axioms active_obstruction
#print axioms refinement
#print axioms sorted_flat
#print axioms toy_max
#print axioms two_fail
#print axioms alt_facts
#print axioms alternating
#print axioms alternating_loss
#print axioms zig_alt
#print axioms adjacent
#print axioms chronological
#print axioms flat_cost
#print axioms sample_max
#print axioms F_concave
#print axioms descending
#print axioms slope_order
#print axioms local_global
#print axioms neighbor_test

end BillProtection
