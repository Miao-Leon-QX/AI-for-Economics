import Std

/- Peak batch size over strictly ordered top-k lists.
   Each position of the ring carries three distinct changing rows F,G,R.
   The batch of a row has a natural-number ID. There are no restrictions
   on how many rows or on how many different IDs may be used.
   Margin arithmetic is over Int, cardinalities are over Nat. -/
namespace Peak

inductive Slot where | F | G | R
  deriving DecidableEq, Repr
open Slot
abbrev Plan := Nat → Slot → Nat
abbrev View := Nat → Bool

def takeId (c : Nat) : View := fun q => decide (q = c)
def val (u : View) (q : Nat) : Int := if u q then 1 else 0
theorem unit (u : View) (q : Nat) : 0 ≤ val u q ∧ val u q ≤ 1 := by
  unfold val
  split <;> omega

def wind (b : Plan) (u : View) (i : Nat) : Int :=
  val u (b i F) + val u (b i G) - val u (b i R)

def count (b : Plan) (c i : Nat) : Nat :=
  (if b i F = c then 1 else 0) + (if b i G = c then 1 else 0) +
  (if b i R = c then 1 else 0)
def load (b : Plan) (c : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => load b c n + count b c n
def Fits (n : Nat) (b : Plan) (k : Nat) := ∀ c, load b c n ≤ k

theorem load_ge (b : Plan) (c n i : Nat) (hi : i < n) :
    count b c i ≤ load b c n := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [load]
    by_cases he : i = n
    · subst i; omega
    · have := ih (by omega); omega

theorem load_many (b : Plan) (c n : Nat) (h : ∀ i, i < n → 1 ≤ count b c i) :
    n ≤ load b c n := by
  induction n with
  | zero => omega
  | succ n ih =>
    have := ih (fun i hi => h i (by omega))
    have := h n (by omega)
    rw [load]; omega

theorem load_only (b : Plan) (c n t : Nat)
    (h : ∀ i, i ≠ t → count b c i = 0) :
    load b c n = if t < n then count b c t else 0 := by
  induction n with
  | zero => simp [load]
  | succ n ih =>
    rw [load, ih]
    by_cases eq : n = t
    · subst t; simp
    · rw [h n eq]; split <;> split <;> omega

theorem two_indices (b : Plan) (c n i j : Nat)
    (hi : i < n) (hj : j < n) (ne : i ≠ j) :
    count b c i + count b c j ≤ load b c n := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [load]
    by_cases ei : i = n
    · subst i; have := load_ge b c n j (by omega); omega
    by_cases ej : j = n
    · subst j; have := load_ge b c n i (by omega); omega
    have := ih (by omega) (by omega); omega

/-- Vertex j -> i. Three changing positions in A are F_i,G_i,R_j.
    In B they are F_j,G_j,R_i. Stable padding adds one before and
    removes one after these three positions. -/
def step (b : Plan) (u : View) (j i : Nat) : Int :=
  (val u (b i F) - val u (b j F)) +
  (val u (b i G) - val u (b j G)) +
  (val u (b j R) - val u (b i R))
theorem step_diff (b : Plan) (u : View) (j i : Nat) :
    step b u j i = wind b u i - wind b u j := by unfold step wind; omega

def walk (b : Plan) (u : View) : Nat → Int
  | 0 => 0
  | j+1 => walk b u j + step b u j (j+1)

theorem telescope (b : Plan) (u : View) (t : Nat) :
    walk b u t = wind b u t - wind b u 0 := by
  induction t with
  | zero => simp [walk]
  | succ t ih => rw [walk,ih,step_diff]; omega

theorem close_walk (b : Plan) (u : View) (t : Nat) :
    walk b u t + step b u t 0 = 0 := by
  rw [telescope,step_diff]; omega

def next (n j : Nat) := if j+1 < n then j+1 else 0
def margin (h : Int) (b : Plan) (u : View) (j : Nat) := h + wind b u j - wind b u 0
def block (h : Int) (b : Plan) (u : View) (j i : Nat) : Prop :=
  let m := margin h b u j
  let a := val u (b i F) - val u (b j F)
  let g := val u (b i G) - val u (b j G)
  1 ≤ m ∧ 1 ≤ m+1 ∧ 1 ≤ m+1+a ∧ 1 ≤ m+1+a+g ∧
  1 ≤ m+1+step b u j i ∧ 1 ≤ m+step b u j i

theorem guard_exact (h : Int) (b : Plan) (u : View) (j i : Nat) :
    block h b u j i ↔ 1 ≤ margin h b u j ∧ 1 ≤ margin h b u i := by
  have hs := step_diff b u j i
  have := unit u (b i F)
  have := unit u (b j F)
  have := unit u (b i R)
  have := unit u (b j R)
  unfold step at hs
  simp only [block,margin,step]
  omega

def Safe (n : Nat) (h : Int) (b : Plan) : Prop :=
  ∀ u j, j < n → block h b u j (next n j)
def Achievable (n : Nat) (h : Int) (k : Nat) : Prop :=
  ∃ b, Safe n h b ∧ Fits n b k

theorem endpoints_iff (n : Nat) (h : Int) (b : Plan) :
    Safe n h b ↔ ∀ u j, j < n → 1 ≤ margin h b u j := by
  constructor
  · intro hs u j hj; exact ((guard_exact ..).mp (hs u j hj)).1
  · intro hm u j hj
    have hn : next n j < n := by unfold next; split <;> omega
    exact (guard_exact ..).mpr ⟨hm u j hj,hm u _ hn⟩

theorem wind_compl (b : Plan) (u : View) (j : Nat) :
    wind b (fun c => !(u c)) j = 1 - wind b u j := by
  have one (x : Nat) : val (fun c => !(u c)) x = 1 - val u x := by
    cases he : u x <;> simp [val,he]
  simp only [wind,one]; omega

theorem unit_iff (n : Nat) (b : Plan) :
    Safe n 1 b ↔ ∀ u j, j < n → wind b u j = wind b u 0 := by
  rw [endpoints_iff]
  constructor
  · intro h u j hj
    have hn := h (fun c => !(u c)) j hj
    have hp := h u j hj
    simp only [margin,wind_compl] at hn hp
    omega
  · intro h u j hj
    rw [margin,h u j hj]; omega

theorem wind_le_count (b : Plan) (c i : Nat) :
    wind b (takeId c) i ≤ (count b c i : Int) := by
  simp [wind,val,takeId,count]
  repeat' split at *
  all_goals omega

theorem positive_at_zero (b : Plan) : ∃ c, 1 ≤ wind b (takeId c) 0 := by
  by_cases e : b 0 F = b 0 R
  · refine ⟨b 0 G,?_⟩
    simp [wind,val,takeId,e]; omega
  · refine ⟨b 0 F,?_⟩
    simp [wind,val,takeId,Ne.symm e]
    split <;> omega

/-- No choice of the IDs is assumed. One batch has at least n members. -/
theorem large_batch {n : Nat} {b : Plan} (hs : Safe n 1 b) :
    ∃ c, n ≤ load b c n := by
  obtain ⟨c,hc⟩ := positive_at_zero b
  refine ⟨c,load_many b c n ?_⟩
  intro i hi
  have hw := (unit_iff n b).mp hs (takeId c) i hi
  have := wind_le_count b c i
  omega

/- A choice bit per link chooses which forward row accompanies R.
   ID zero is the long batch, and i+1 is the short pair on link i. -/
def scheme (pick : Nat → Bool) : Plan := fun i s =>
  match s with
  | F => if pick i then i+1 else 0
  | G => if pick i then 0 else i+1
  | R => i+1

theorem scheme_safe (n : Nat) (pick : Nat → Bool) : Safe n 1 (scheme pick) := by
  have hw (u : View) (i) : wind (scheme pick) u i = val u 0 := by
    unfold wind
    cases h : pick i <;> simp [scheme,h] <;> omega
  exact (unit_iff ..).mpr (by intro u j _; rw [hw,hw])

theorem short_load (pick : Nat → Bool) (t n : Nat) :
    load (scheme pick) (t+1) n = if t < n then 2 else 0 := by
  have h (i : Nat) : count (scheme pick) (t+1) i = if i = t then 2 else 0 := by
    cases he : pick i <;> simp [count,scheme,he] <;> split <;> omega
  rw [load_only _ _ _ t (fun i ne => by simp [h,ne]),h t]
  simp

theorem long_load (pick : Nat → Bool) (n : Nat) :
    load (scheme pick) 0 n = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [load,ih]
    cases he : pick n <;> simp [count,scheme,he]

theorem scheme_fits (n : Nat) (hn : 2 ≤ n) (pick : Nat → Bool) :
    Fits n (scheme pick) n := by
  intro c
  cases c with
  | zero => exact Nat.le_of_eq (long_load pick n)
  | succ t => rw [short_load]; split <;> omega

theorem strict_threshold (n k : Nat) (hn : 3 ≤ n) :
    Achievable n 1 k ↔ n ≤ k := by
  constructor
  · rintro ⟨b,hs,hk⟩
    obtain ⟨c,hc⟩ := large_batch hs
    exact Nat.le_trans hc (hk c)
  · intro h
    refine ⟨scheme (fun _ => false),scheme_safe n _,?_⟩
    exact fun c => Nat.le_trans (scheme_fits n (by omega) (fun _ => false) c) h

theorem local_pair (n i : Nat) (hn : 3 ≤ n) (hi : i < n) (s : Slot) :
    ∃ b, Safe n 1 b ∧ Fits n b n ∧ load b (b i s) n = 2 := by
  have ex : ∃ p, scheme p i s = i+1 := by
    cases s
    · exact ⟨fun _ => true, rfl⟩
    · exact ⟨fun _ => false,rfl⟩
    · exact ⟨fun _ => true,rfl⟩
  obtain ⟨p,hp⟩ := ex
  exact ⟨scheme p,scheme_safe n _,scheme_fits _ (by omega) p,
    by rw [hp,short_load,if_pos hi]⟩

theorem pair_separable (n i j : Nat) (hn : 3 ≤ n) (_hi : i < n) (_hj : j < n)
    (s t : Slot) (ne : i ≠ j ∨ s ≠ t) :
    ∃ b, Safe n 1 b ∧ Fits n b n ∧ b i s ≠ b j t := by
  have ex : ∃ p, scheme p i s ≠ scheme p j t := by
    by_cases eq : i = j
    · subst j
      by_cases he : scheme (fun _ => true) i s = scheme (fun _ => true) i t
      · refine ⟨fun _ => false,?_⟩
        cases s <;> cases t <;> simp_all [scheme]
      · exact ⟨_,he⟩
    · have choose (y : Slot) : ∃ p, scheme p i y = i+1 := by
        cases y
        · exact ⟨fun _ => true,rfl⟩
        · exact ⟨fun _ => false,rfl⟩
        · exact ⟨fun _ => false,rfl⟩
      obtain ⟨p,hp⟩ := choose s
      refine ⟨p,?_⟩
      rw [hp]
      cases t <;> cases he : p j <;> simp [scheme,he,eq]
  obtain ⟨p,hp⟩ := ex
  exact ⟨scheme p,scheme_safe n p,scheme_fits _ (by omega) p,hp⟩
end Peak

namespace Peak
open Slot

theorem count_pos (b : Plan) (i : Nat) (s : Slot) :
    1 ≤ count b (b i s) i := by
  cases s <;> simp [count] <;> omega

theorem count_one (b : Plan) (i c : Nat) (h : count b c i = 1) :
    wind b (takeId c) i ≠ 0 := by
  simp only [count] at h
  simp [wind,val,takeId]
  repeat' split at *
  all_goals omega

theorem count_none (b : Plan) (i c : Nat) (h : count b c i = 0) :
    wind b (takeId c) i = 0 := by
  simp only [count] at h
  simp [wind,val,takeId]
  repeat' split at *
  all_goals omega

/-- The existential local two-row plan is also locally minimal. -/
theorem no_singleton (n : Nat) (hn : 3 ≤ n) (b : Plan) (hs : Safe n 1 b)
    (i : Nat) (hi : i < n) (s : Slot) : 2 ≤ load b (b i s) n := by
  let j := if i = 0 then 1 else 0
  have hj : j < n := by unfold j; split <;> omega
  have ne : i ≠ j := by unfold j; split <;> omega
  have h := two_indices b (b i s) n i j hi hj ne
  have hp := count_pos b i s
  by_cases test : load b (b i s) n < 2
  · have h₁ := count_one b i (b i s) (by omega)
    have h₂ := count_none b j (b i s) (by omega)
    have eq := (unit_iff n b).mp hs (takeId (b i s))
    rw [eq i hi, ← eq j hj, h₂] at h₁
    contradiction
  · omega

/-- At h in [2,3], pair F with R. All G rows can remain singletons. -/
def duos : Plan := fun i s =>
  match s with
  | F | R => 2*i
  | G => 2*i+1

theorem duo_safe (n : Nat) (h : Int) (hh : 2 ≤ h) : Safe n h duos := by
  apply (endpoints_iff ..).mpr
  intro u j _
  have hw (i : Nat) : wind duos u i = val u (2*i+1) := by
    simp only [wind,duos]; omega
  rw [margin,hw,hw]
  have := unit u (2*j+1)
  have := unit u (2*0+1)
  omega

theorem duo_fits (n : Nat) : Fits n duos 2 := by
  intro c
  have hs (i : Nat) (ne : i ≠ c/2) : count duos c i = 0 := by
    simp only [count,duos]; split <;> split <;> omega
  rw [load_only _ _ _ (c/2) hs]
  split
  · simp only [count,duos]; split <;> split <;> omega
  · omega

def single : Plan := fun i s =>
  match s with
  | F => 3*i
  | G => 3*i+1
  | R => 3*i+2

theorem single_fits (n : Nat) : Fits n single 1 := by
  intro c
  have hs (i : Nat) (ne : i ≠ c/3) : count single c i = 0 := by
    simp only [count,single]; split <;> split <;> split <;> omega
  rw [load_only _ _ _ (c/3) hs]
  split
  · simp only [count,single]; split <;> split <;> split <;> omega
  · omega

theorem wind_range (b : Plan) (u : View) (i : Nat) :
    -1 ≤ wind b u i ∧ wind b u i ≤ 2 := by
  have := unit u (b i F)
  have := unit u (b i G)
  have := unit u (b i R)
  unfold wind; omega

theorem any_safe (n : Nat) (b : Plan) (h : Int) (hh : 4 ≤ h) : Safe n h b := by
  apply (endpoints_iff ..).mpr
  intro u j _
  have := wind_range b u j
  have := wind_range b u 0
  unfold margin; omega

theorem different {b : Plan} {n i j : Nat} (h : Fits n b 1)
    (hi : i < n) (hj : j < n) (s t : Slot) (hne : i ≠ j ∨ s ≠ t) :
    b i s ≠ b j t := by
  intro e
  have one := h (b i s)
  by_cases eq : i = j
  · subst j
    have hh := load_ge b (b i s) n i hi
    have ne : s ≠ t := by simp_all
    cases s <;> cases t <;> simp_all [count] <;> omega
  · have h₂ := two_indices b (b i s) n i j hi hj eq
    have h₃ := count_pos b i s
    have h₄ := count_pos b j t
    rw [← e] at h₄
    omega

theorem singleton_failure (n : Nat) (hn : 3 ≤ n) (h : Int) (hh : h < 4)
    (b : Plan) (hb : Fits n b 1) : ¬ Safe n h b := by
  let u : View := fun c => decide (c = b 0 F ∨ c = b 0 G ∨ c = b 1 R)
  have hzero : 0 < n := by omega
  have hone : 1 < n := by omega
  have zeroR : val u (b 0 R) = 0 := by
    simp [u,val,different hb hzero hzero R F (by decide),
      different hb hzero hzero R G (by decide), different hb hzero hone R R (by decide)]
  have oneF : val u (b 1 F) = 0 := by
    simp [u,val,different hb hone hzero F F (by decide),
      different hb hone hzero F G (by decide), different hb hone hone F R (by decide)]
  have oneG : val u (b 1 G) = 0 := by
    simp [u,val,different hb hone hzero G F (by decide),
      different hb hone hzero G G (by decide), different hb hone hone G R (by decide)]
  have w₀ : wind b u 0 = 2 := by
    rw [wind,zeroR]; simp [u,val]
  have w₁ : wind b u 1 = -1 := by
    rw [wind,oneF,oneG]; simp [u,val]
  intro hs
  have H := (endpoints_iff ..).mp hs u 1 hone
  rw [margin,w₁,w₀] at H; omega

/-- Exact peak after increasing the reserve by one or two hits. -/
theorem two_threshold (n k : Nat) (hn : 3 ≤ n) (h : Int) (lo : 2 ≤ h) (hi : h < 4) :
    Achievable n h k ↔ 2 ≤ k := by
  constructor
  · rintro ⟨b,hs,hk⟩
    by_cases e : k ≤ 1
    · exact False.elim (singleton_failure n hn h hi b (fun c => Nat.le_trans (hk c) e) hs)
    · omega
  · intro hk
    exact ⟨duos,duo_safe n h lo,fun c => Nat.le_trans (duo_fits n c) hk⟩

theorem one_threshold (n k : Nat) (hn : 3 ≤ n) (h : Int) (lo : 4 ≤ h) :
    Achievable n h k ↔ 1 ≤ k := by
  constructor
  · rintro ⟨b,_,hk⟩
    exact Nat.le_trans (count_pos b 0 F)
      (Nat.le_trans (load_ge b _ n 0 (by omega)) (hk _))
  · intro hk
    exact ⟨single,any_safe n single h lo,fun c => Nat.le_trans (single_fits n c) hk⟩

/-- With the same changing rows, requiring 0 instead of 1 is equivalent
    to adding one to the permanent lead. -/
def TieOK (n : Nat) (b : Plan) : Prop :=
  ∀ u j, j < n →
    let i := next n j
    let m := margin 1 b u j
    let a := val u (b i F) - val u (b j F)
    let g := val u (b i G) - val u (b j G)
    0 ≤ m ∧ 0 ≤ m+1 ∧ 0 ≤ m+1+a ∧ 0 ≤ m+1+a+g ∧
    0 ≤ m+1+step b u j i ∧ 0 ≤ m+step b u j i

theorem tie_iff (n : Nat) (b : Plan) : TieOK n b ↔ Safe n 2 b := by
  unfold TieOK Safe
  apply forall_congr'; intro u
  apply forall_congr'; intro j
  apply forall_congr'; intro _
  simp only [block,margin]
  omega

theorem tie_threshold (n k : Nat) (hn : 3 ≤ n) :
    (∃ b, TieOK n b ∧ Fits n b k) ↔ 2 ≤ k := by
  simp only [tie_iff]
  exact two_threshold n k hn 2 (by decide) (by decide)

end Peak

namespace Peak

/-- Counts within one batch at two cuts, measured in the same raw A-B
    coordinates. The union of both positive sets, the first negative set,
    and the second negative set are pairwise disjoint. -/
structure Counts where
  size : Nat
  unionPos : Nat
  p : Nat
  q : Nat
  a : Nat
  b : Nat
  fp : p ≤ unionPos
  fq : q ≤ unionPos
  disjoint : unionPos + a + b ≤ size

def gain (c : Counts) := min c.p c.a + min c.q c.b

/-- Cancelling signs within a batch raises its worst contribution by
    exactly their overlap. This works for either orientation. -/
theorem cancel (p a : Nat) :
    min (0 : Int) ((p : Int) - a) = (min p a : Nat) - (a : Int) ∧
    min (0 : Int) ((a : Int) - p) = (min p a : Nat) - (p : Int) := by
  omega

theorem batch_budget (c : Counts) :
    gain c ≤ c.unionPos + (c.size - 2) := by
  have := c.fp
  have := c.fq
  have := c.disjoint
  unfold gain
  by_cases h : c.unionPos = 0 <;> omega

def total (f : Counts → Nat) : List Counts → Nat
  | [] => 0
  | c::cs => f c + total f cs

/-- Each unit of excess demand needs a row beyond the first two in
    some batch. This also covers singletons and unused rows. -/
theorem two_cut_budget (cs : List Counts) :
    total (fun c => min c.p c.a) cs + total (fun c => min c.q c.b) cs ≤
    total Counts.unionPos cs + total (fun c => c.size - 2) cs := by
  induction cs with
  | nil => simp [total]
  | cons c cs ih =>
    have h := batch_budget c
    unfold gain at h
    simp only [total]
    omega

theorem two_cut_lower (cs : List Counts) (d e : Nat)
    (hd : d ≤ total (fun c => min c.p c.a) cs)
    (he : e ≤ total (fun c => min c.q c.b) cs)
    (hs : total Counts.unionPos cs < d+e) :
    ∃ c ∈ cs, 3 ≤ c.size := by
  have h := two_cut_budget cs
  have zero (xs : List Counts) (hh : ∀ c ∈ xs, ¬3 ≤ c.size) :
      total (fun c => c.size-2) xs = 0 := by
    induction xs with
    | nil => rfl
    | cons c xs ih =>
      have hz := hh c (by simp)
      rw [total, ih (fun y hy => hh y (by simp [hy]))]
      omega
  by_cases pos : ∃ c ∈ cs, 3 ≤ c.size
  · exact pos
  · have z := zero cs (fun c hc h3 => pos ⟨c,hc,h3⟩)
    omega

/-- The data premises (3,3,5) are checked separately from frozen ranks. -/
theorem worker_example (cs : List Counts)
    (hd : 3 ≤ total (fun c => min c.p c.a) cs)
    (he : 3 ≤ total (fun c => min c.q c.b) cs)
    (hs : total Counts.unionPos cs = 5) :
    ∃ c ∈ cs, 3 ≤ c.size :=
  two_cut_lower cs 3 3 hd he (by omega)

end Peak

namespace Peak
/-- A finite set of cuts has two designated anchors. In each batch, u
    and v count distinct positive and negative rows in the union. An
    extra weight t covers duplicate positive incidences after removal
    of either anchor. The anchors have at most o common negatives.
    Left, right and rest count within-batch cancellations. -/
structure Budget where
  size : Nat
  u : Nat
  v : Nat
  t : Nat
  o : Nat
  left : Nat
  right : Nat
  rest : Nat
  nonempty : 1 ≤ size
  disjoint : u + v ≤ size
  removeLeft : right + rest ≤ u + t
  removeRight : left + rest ≤ u + t
  anchors : left + right ≤ v + o
  noNeg : v = 0 → left + right + rest = 0

def saved (c : Budget) := c.left + c.right + c.rest
def joins (c : Budget) := c.size - 1
def toll (c : Budget) := c.t + c.o
def cost (c : Budget) := if c.size ≥ 2 then c.size else 0
def triples (c : Budget) := if c.size = 3 then 1 else 0

theorem per_batch (c : Budget) : saved c ≤ joins c + toll c := by
  have := c.nonempty
  have := c.disjoint
  have := c.removeLeft
  have := c.removeRight
  have := c.anchors
  have := c.noNeg
  unfold saved joins toll
  omega

def sumB (f : Budget → Nat) : List Budget → Nat
  | [] => 0
  | c::cs => f c + sumB f cs

theorem join_bound (cs : List Budget) :
    sumB saved cs ≤ sumB joins cs + sumB toll cs := by
  induction cs with
  | nil => simp [sumB]
  | cons c cs ih =>
    have := per_batch c
    simp only [sumB]
    omega

theorem group_count (cs : List Budget) :
    sumB Budget.size cs = sumB joins cs + cs.length := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have := c.nonempty
    simp only [sumB,joins,List.length_cons] at *
    omega

theorem cap_three (cs : List Budget) (h : ∀ c ∈ cs, c.size ≤ 3) :
    sumB cost cs + sumB triples cs = 2 * sumB joins cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have one := h c (by simp)
    have nextB := ih (fun y hy => h y (by simp [hy]))
    have hx : cost c + triples c = 2 * joins c := by
      simp only [cost,triples,joins]; split <;> split <;> omega
    simp only [sumB]
    omega

theorem worker_groups (cs : List Budget) (n : sumB Budget.size cs = 36)
    (d : 25 ≤ sumB saved cs) (w : sumB toll cs ≤ 11) :
    14 ≤ sumB joins cs ∧ cs.length ≤ 22 := by
  have := join_bound cs
  have := group_count cs
  omega

/-- At all five cuts every positive row must participate. The negative
    rows used at k=44 and 114 have at most two in common. -/
theorem worker_cost (allCost p q a b : Nat)
    (disjoint : p+q ≤ allCost) (pos : 13 ≤ p)
    (k44 : 3 ≤ a) (k114 : 9 ≤ b) (ov : a+b ≤ q+2) :
    23 ≤ allCost := by omega

theorem worker_frontier (cs : List Budget) (cap : ∀ c ∈ cs, c.size ≤ 3)
    (d : 25 ≤ sumB saved cs) (w : sumB toll cs ≤ 11)
    (base : 23 ≤ sumB cost cs) (t : Nat) (limit : sumB triples cs ≤ t) :
    max 23 (28 - t) ≤ sumB cost cs := by
  have := join_bound cs
  have := cap_three cs cap
  omega
end Peak

namespace Peak
/-- For any one eligible capacity, oriented endpoint leads are positive
    integers. The selected row and its complement have changes d and
    z-x-d. If ties are acceptable, all four visible subsets are safe.
    The same row/complement split works at all such capacities. -/
theorem tie_single_row (x z d : Int) (h : 1 ≤ x) (k : 1 ≤ z)
    (lo : -1 ≤ d) (hi : d ≤ 1) :
    0 ≤ x ∧ 0 ≤ x+d ∧ 0 ≤ z-d ∧ 0 ≤ z := by omega
end Peak

#print axioms Peak.unit
#print axioms Peak.load_ge
#print axioms Peak.load_many
#print axioms Peak.load_only
#print axioms Peak.two_indices
#print axioms Peak.step_diff
#print axioms Peak.telescope
#print axioms Peak.close_walk
#print axioms Peak.guard_exact
#print axioms Peak.endpoints_iff
#print axioms Peak.wind_compl
#print axioms Peak.unit_iff
#print axioms Peak.wind_le_count
#print axioms Peak.positive_at_zero
#print axioms Peak.large_batch
#print axioms Peak.scheme_safe
#print axioms Peak.short_load
#print axioms Peak.long_load
#print axioms Peak.scheme_fits
#print axioms Peak.strict_threshold
#print axioms Peak.local_pair
#print axioms Peak.pair_separable
#print axioms Peak.count_pos
#print axioms Peak.count_one
#print axioms Peak.count_none
#print axioms Peak.no_singleton
#print axioms Peak.duo_safe
#print axioms Peak.duo_fits
#print axioms Peak.single_fits
#print axioms Peak.wind_range
#print axioms Peak.any_safe
#print axioms Peak.different
#print axioms Peak.singleton_failure
#print axioms Peak.two_threshold
#print axioms Peak.one_threshold
#print axioms Peak.tie_iff
#print axioms Peak.tie_threshold
#print axioms Peak.cancel
#print axioms Peak.batch_budget
#print axioms Peak.two_cut_budget
#print axioms Peak.two_cut_lower
#print axioms Peak.worker_example
#print axioms Peak.per_batch
#print axioms Peak.join_bound
#print axioms Peak.group_count
#print axioms Peak.cap_three
#print axioms Peak.worker_groups
#print axioms Peak.worker_cost
#print axioms Peak.worker_frontier
#print axioms Peak.tie_single_row
