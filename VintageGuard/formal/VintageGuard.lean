import Std

/- No Mathlib, external prover, or numerical oracle. Integer margins count hits. -/
namespace VintageGuard

def picked (r k : Nat) : Int := if r ≤ k then 1 else 0

/-- Each changed binary outcome contributes one signed half-open rank interval. -/
theorem rank_interval (a b k : Nat) (y z : Int)
    (hy : y = 0 ∨ y = 1) (hz : z = 0 ∨ z = 1) :
    (picked a k - picked b k) * z - (picked a k - picked b k) * y =
    if a ≤ k ∧ k < b then z - y else if b ≤ k ∧ k < a then y - z else 0 := by
  rcases hy with rfl | rfl <;> rcases hz with rfl | rfl <;>
    simp [picked] <;> (repeat' split) <;> omega

/-- A list of independently visible signed batch deltas. -/
inductive Reach : List Int → Int → Prop where
 | nil : Reach [] 0
 | skip {x xs r} : Reach xs r → Reach (x::xs) r
 | take {x xs r} : Reach xs r → Reach (x::xs) (x+r)

def low : List Int → Int
 | [] => 0
 | x::xs => min 0 x + low xs

theorem lower {xs r} (h : Reach xs r) : low xs ≤ r := by
  induction h with
  | nil => simp [low]
  | skip _ ih => simp only [low]; omega
  | take _ ih => simp only [low]; omega

theorem attained (xs : List Int) : Reach xs (low xs) := by
  induction xs with
  | nil => exact .nil
  | cons x xs ih =>
    by_cases h : x ≤ 0
    · simpa [low, Int.min_eq_right h] using Reach.take (x := x) ih
    · have hh : 0 ≤ x := by omega
      simpa [low, Int.min_eq_left hh] using Reach.skip (x := x) ih

/-- Merging all coordinated batches cannot lower the worst visible margin. -/
theorem merge (xs : List Int) : low xs ≤ min 0 xs.sum := by
  induction xs with
  | nil => simp [low]
  | cons x xs ih => simp only [low,List.sum_cons]; omega

theorem low_append (xs ys : List Int) : low (xs ++ ys) = low xs + low ys := by
  induction xs with
  | nil => simp [low]
  | cons x xs ih => simp [low,ih,Int.add_assoc]

def Safe (m : Int) (xs : List Int) : Prop := ∀ r, Reach xs r → 1 ≤ m + r

theorem sharp (m : Int) (xs : List Int) : Safe m xs ↔ 1 ≤ m + low xs :=
  ⟨fun h => h _ (attained xs), fun h _ hr => by have := lower hr; omega⟩

theorem coarsen (m : Int) (batches free : List Int)
    (h : Safe m (batches ++ free)) : Safe m (batches.sum :: free) := by
  rw [sharp,low_append] at h
  rw [sharp,low]
  have := merge batches
  omega

/-- n is total adverse depth, pB and nB are the two depths in the bundle.
    Free adverse depth equals n - nB. All quantities refer to one oriented k. -/
theorem bundle_iff (m n pB nB : Int) (free : List Int)
    (hf : low free = nB - n) (hp : 0 ≤ pB) (hn : 0 ≤ nB) :
    Safe m ((pB-nB)::free) ↔
      max 0 (1-m+n) ≤ pB ∧ max 0 (1-m+n) ≤ nB := by
  rw [sharp, low, hf]
  omega

theorem simultaneous (m n pB nB : Nat → Int) (free : Nat → List Int)
    (hf : ∀ k, low (free k) = nB k - n k)
    (hp : ∀ k, 0 ≤ pB k) (hn : ∀ k, 0 ≤ nB k) :
    (∀ k, Safe (m k) ((pB k - nB k)::free k)) ↔
    (∀ k, max 0 (1-m k+n k) ≤ pB k) ∧ (∀ k, max 0 (1-m k+n k) ≤ nB k) := by
  simp only [bundle_iff _ _ _ _ _ (hf _) (hp _) (hn _), forall_and]

/-- Both strict endpoints guarantee enough rows of either sign. -/
theorem enough (m p n : Int) (hp : 0 ≤ p) (hn : 0 ≤ n)
    (h₀ : 1 ≤ m) (h₁ : 1 ≤ m+p-n) :
    max 0 (1-m+n) ≤ min p n := by omega

/-- Local orientation reversal exchanges sign roles without changing the need
    to cover with BOTH colours. -/
theorem swap_colours (d p n : Int) :
    (d ≤ p ∧ d ≤ n) ↔ (d ≤ n ∧ d ≤ p) := and_comm

end VintageGuard

namespace VintageGuard
/- Each distinct Nat identifier denotes one available half-open interval.
   The Run relation records a legal greedy trace, one selection per step. -/
structure Span where
  left : Nat
  right : Nat

abbrev Intervals := Nat → Span
abbrev Pool := Nat → Prop
abbrev Demand := Nat → Nat
def bit (I : Intervals) (x k : Nat) : Nat :=
  if (I x).left ≤ k ∧ k < (I x).right then 1 else 0

def depth (I : Intervals) (k : Nat) : List Nat → Nat
  | [] => 0
  | x::xs => bit I x k + depth I k xs

def Covers (I : Intervals) (A : Pool) (d : Demand) (xs : List Nat) : Prop :=
  xs.Nodup ∧ (∀ x ∈ xs, A x) ∧ (∀ k, d k ≤ depth I k xs)

def dec (I : Intervals) (g : Nat) (d : Demand) : Demand := fun k => d k - bit I g k
def dropId (A : Pool) (g : Nat) : Pool := fun x => A x ∧ x ≠ g

inductive Run (I : Intervals) : Pool → Demand → List Nat → Prop where
  | stop {A d} (done : ∀ k, d k = 0) : Run I A d []
  | step {A : Pool} {d : Demand} {g k : Nat} {gs : List Nat}
      (need : 0 < d k) (first : ∀ j, j < k → d j = 0)
      (avail : A g) (active : bit I g k = 1)
      (best : ∀ x, A x → bit I x k = 1 → (I x).right ≤ (I g).right)
      (rest : Run I (dropId A g) (dec I g d) gs) : Run I A d (g::gs)

theorem depth_perm (I : Intervals) (k : Nat) {xs ys : List Nat}
    (h : xs.Perm ys) : depth I k xs = depth I k ys := by
  induction h with
  | nil => rfl
  | cons a _ ih => simp [depth,ih]
  | swap a b l => simp only [depth]; omega
  | trans _ _ ih ih' => exact ih.trans ih'

theorem positive {I : Intervals} {k : Nat} {xs : List Nat} (h : 0 < depth I k xs) :
    ∃ x ∈ xs, bit I x k = 1 := by
  induction xs with
  | nil => simp [depth] at h
  | cons a l ih =>
    by_cases ha : bit I a k = 1
    · exact ⟨a,by simp,ha⟩
    · have hb : bit I a k = 0 := by unfold bit at *; split <;> simp_all
      simp only [depth,hb,Nat.zero_add] at h
      obtain ⟨x,hx,he⟩ := ih h
      exact ⟨x,by simp [hx],he⟩

theorem run_covers {I : Intervals} {A : Pool} {d : Demand} {gs : List Nat}
    (h : Run I A d gs) : Covers I A d gs := by
  induction h with
  | stop done => simp [Covers,done,depth]
  | @step A d g k gs _ _ ha _ _ _ ih =>
    obtain ⟨distinct,adm,cv⟩ := ih
    refine ⟨List.nodup_cons.mpr ⟨fun hmem => (adm g hmem).2 rfl,distinct⟩,?_,?_⟩
    · intro x hx
      rcases List.mem_cons.mp hx with h | h
      · exact h.symm ▸ ha
      · exact (adm x h).1
    · intro j
      have hj := cv j
      simp only [dec,depth] at *
      omega

/-- Exchange: erase the greedy row if present, otherwise erase one covering
    the first deficit. Greedy reach dominates that row at every later point. -/
theorem greedy_optimal {I : Intervals} {A : Pool} {d : Demand} {gs : List Nat}
    (h : Run I A d gs) : ∀ xs, Covers I A d xs → gs.length ≤ xs.length := by
  induction h with
  | stop _ => simp
  | @step A d g k gs need first avail active best rest ih =>
    intro xs hx
    obtain ⟨nd,adm,cv⟩ := hx
    have ex : ∃ x ∈ xs, bit I x k = 1 ∧ g ∉ xs.erase x := by
      by_cases hg : g ∈ xs
      · exact ⟨g,hg,active,nd.not_mem_erase⟩
      · obtain ⟨x,hx,hb⟩ := positive (Nat.lt_of_lt_of_le need (cv k))
        exact ⟨x,hx,hb,fun bad => hg (List.mem_of_mem_erase bad)⟩
    obtain ⟨x,hmem,hbit,hout⟩ := ex
    have dom := best x (adm x hmem) hbit
    have perm := List.perm_cons_erase hmem
    have reduced : Covers I (dropId A g) (dec I g d) (xs.erase x) := by
      refine ⟨nd.erase x,?_,?_⟩
      · intro y hy
        exact ⟨adm y (List.mem_of_mem_erase hy), fun e => hout (e ▸ hy)⟩
      · intro j
        have hj := cv j
        rw [depth_perm I j perm,depth] at hj
        unfold dec
        by_cases before : j < k
        · simp [first j before]
        · have dominates : bit I x j ≤ bit I g j := by
            unfold bit at active ⊢
            split at active <;> split <;> split <;> omega
          omega
    have hlen := ih _ reduced
    have eq := perm.length_eq
    simp only [List.length_cons] at *
    omega

theorem two_covers_minimum {I : Intervals} {A B : Pool} {d : Demand}
    {p n xs ys : List Nat} (a : Run I A d p) (b : Run I B d n)
    (u : Covers I A d xs) (v : Covers I B d ys) :
    p.length + n.length ≤ xs.length + ys.length :=
  Nat.add_le_add (greedy_optimal a xs u) (greedy_optimal b ys v)

end VintageGuard

namespace VintageGuard
/- A row contributes w * y, with signed list difference w in {-1,0,1}.
   If both endpoints agree but an interior observation goes below their minimum,
   this is an adverse round trip. -/
structure Observation where
  w : Int
  old : Bool
  mid : Bool
  latest : Bool
  lo : -1 ≤ w
  hi : w ≤ 1

def value (w : Int) (b : Bool) : Int := if b then w else 0
def base (r : Observation) := min (value r.w r.old) (value r.w r.latest)
def actual (r : Observation) := value r.w r.mid
def hidden (r : Observation) : Int :=
  if r.old = r.latest ∧ r.mid ≠ r.old ∧ actual r < base r then 1 else 0
def slack (r : Observation) := max 0 (actual r - base r)

theorem row_accounting (r : Observation) :
    actual r = base r + slack r - hidden r := by
  rcases r with ⟨w,a,b,c,l,h⟩
  cases a <;> cases b <;> cases c <;>
    simp [hidden,slack,actual,base,value] <;> (repeat' split) <;> omega

def total (f : Observation → Int) : List Observation → Int
  | [] => 0
  | r::rs => f r + total f rs

theorem accounting (rs : List Observation) :
    total actual rs = total base rs + total slack rs - total hidden rs := by
  induction rs with
  | nil => simp [total]
  | cons r rs ih => simp only [total]; have := row_accounting r; omega

theorem hidden_lower_bound (rs : List Observation) :
    total base rs - total actual rs ≤ total hidden rs := by
  have hs : 0 ≤ total slack rs := by
    induction rs with
    | nil => simp [total]
    | cons r rs ih =>
      simp only [total]
      have hh : 0 ≤ slack r := by unfold slack; omega
      omega
  have := accounting rs
  omega

end VintageGuard

namespace VintageGuard
/-- Total conflict counts changed labels inside the symmetric difference.
    Margins are oriented towards the common strict endpoint winner. -/
theorem conflict_test (m₀ m₁ p n : Int) (balance : m₁ = m₀+p-n) :
    2*(m₀-n) = m₀+m₁-(p+n) ∧
    (m₀-n < 0 ↔ m₀+m₁ < p+n) ∧
    (m₀-n = 0 ↔ m₀+m₁ = p+n) := by omega

theorem required_depth (m₀ m₁ p n d : Int) (balance : m₁ = m₀+p-n)
    (hd : d = max 0 (1-m₀+n)) :
    2*d = max 0 (2+(p+n)-(m₀+m₁)) := by omega

end VintageGuard

namespace VintageGuard

/- Finite-pool totality. The trace relation above no longer requires the user
   to assume that an optimal greedy execution exists. -/
theorem first_need (d : Demand) (h : ∃ k, 0 < d k) :
    ∃ k, 0 < d k ∧ ∀ j, j < k → d j = 0 := by
  obtain ⟨k,hk⟩ := h
  induction k using Nat.strongRecOn with
  | ind k ih =>
    by_cases h : ∃ j, j < k ∧ 0 < d j
    · obtain ⟨j,hj,hp⟩ := h
      exact ih j hj hp
    · refine ⟨k,hk,?_⟩
      intro j lt
      have hh : ¬0 < d j := fun hh => h ⟨j,lt,hh⟩
      omega

theorem choose_max (f : Nat → Nat) (xs : List Nat) (hn : xs ≠ []) :
    ∃ g ∈ xs, ∀ x ∈ xs, f x ≤ f g := by
  induction xs with
  | nil => contradiction
  | cons a l ih =>
    by_cases e : l = []
    · exact ⟨a,by simp,by simp [e]⟩
    obtain ⟨g,hg,hbest⟩ := ih e
    by_cases ha : f a ≤ f g
    · refine ⟨g,by simp [hg],?_⟩
      intro x hx
      rcases List.mem_cons.mp hx with he | hl
      · exact he.symm ▸ ha
      · exact hbest x hl
    · refine ⟨a,by simp,?_⟩
      intro x hx
      rcases List.mem_cons.mp hx with he | hl
      · simp [he]
      · have := hbest x hl
        omega

theorem exists_trace (I : Intervals) (xs : List Nat) (d : Demand)
    (nd : xs.Nodup) (cap : ∀ j, d j ≤ depth I j xs) :
    ∃ gs, Run I (fun x => x ∈ xs) d gs := by
  suffices aux : ∀ fuel, ∀ ys : List Nat, ∀ e : Demand, ys.length ≤ fuel →
      ys.Nodup → (∀ j, e j ≤ depth I j ys) →
      ∃ gs, Run I (fun x => x ∈ ys) e gs from
    aux xs.length xs d (Nat.le_refl _) nd cap
  intro fuel
  induction fuel with
  | zero =>
    intro ys e hl _ hc
    have hy : ys = [] := by simpa using hl
    subst ys
    exact ⟨[], .stop (fun j => by simpa [depth] using hc j)⟩
  | succ fuel ih =>
    intro ys e hl hnd hc
    by_cases need : ∃ k, 0 < e k
    · obtain ⟨k,hk,hfirst⟩ := first_need e need
      obtain ⟨x,hx,hbit⟩ := positive (Nat.lt_of_lt_of_le hk (hc k))
      let live := ys.filter (fun i => decide (bit I i k = 1))
      have mem (i) : i ∈ live ↔ i ∈ ys ∧ bit I i k = 1 := by simp [live]
      have hx' := (mem x).mpr ⟨hx,hbit⟩
      have hn : live ≠ [] := by intro he; rw [he] at hx'; contradiction
      obtain ⟨g,hg,hbest⟩ := choose_max (fun i => (I i).right) live hn
      obtain ⟨ha,hactive⟩ := (mem g).mp hg
      have perm := List.perm_cons_erase ha
      have short : (ys.erase g).length ≤ fuel := by
        have h := perm.length_eq
        simp only [List.length_cons] at h
        omega
      have hc' : ∀ j, dec I g e j ≤ depth I j (ys.erase g) := by
        intro j
        have hh := hc j
        rw [depth_perm I j perm,depth] at hh
        unfold dec
        omega
      obtain ⟨gs,hr⟩ := ih (ys.erase g) (dec I g e) short (hnd.erase g) hc'
      have eq : (fun i => i ∈ ys.erase g) = dropId (fun i => i ∈ ys) g := by
        funext i
        simp only [hnd.mem_erase_iff,dropId,and_comm]
      rw [eq] at hr
      exact ⟨g::gs, .step hk hfirst ha hactive
        (fun z hz hb => hbest z ((mem z).mpr ⟨hz,hb⟩)) hr⟩
    · refine ⟨[], .stop ?_⟩
      intro j
      have : ¬0 < e j := fun h => need ⟨j,h⟩
      omega

end VintageGuard

namespace VintageGuard

def Subpool (pool xs : List Nat) : Prop := xs.Nodup ∧ ∀ x ∈ xs, x ∈ pool

theorem depth_mono (I : Intervals) (k : Nat) (pool xs : List Nat)
    (hp : pool.Nodup) (h : Subpool pool xs) : depth I k xs ≤ depth I k pool := by
  induction xs generalizing pool with
  | nil => simp [depth]
  | cons a xs ih =>
    obtain ⟨nd,sub⟩ := h
    obtain ⟨out,tail⟩ := List.nodup_cons.mp nd
    have ha := sub a (by simp)
    have hs : Subpool (pool.erase a) xs := by
      refine ⟨tail,?_⟩
      intro x hx
      rw [hp.mem_erase_iff]
      exact ⟨fun eq => out (eq ▸ hx),sub x (by simp [hx])⟩
    rw [depth_perm I k (List.perm_cons_erase ha),depth,depth]
    exact Nat.add_le_add_left (ih _ (hp.erase a) hs) _

def freeDeltas (p n : Nat) : List Int := List.replicate p 1 ++ List.replicate n (-1)

theorem free_low (p n : Nat) : low (freeDeltas p n) = -(n : Int) := by
  have pos : low (List.replicate p 1) = 0 := by
    induction p with
    | zero => simp [low]
    | succ p ih => simp [List.replicate_succ,low,ih]; omega
  have neg : low (List.replicate n (-1)) = -(n : Int) := by
    induction n with
    | zero => simp [low]
    | succ n ih => simp only [List.replicate_succ,low,ih]; omega
  simp [freeDeltas,low_append,pos,neg]

/-- P and N are the disjoint sign pools for A minus B, before local orientation.
    The same switch is used for available and selected rows. -/
def oriented (I : Intervals) (rev : Nat → Bool) (k : Nat) (p n : List Nat) : Nat :=
  if rev k then depth I k n else depth I k p

def required (I : Intervals) (rev : Nat → Bool) (m : Nat → Int)
    (P N : List Nat) (k : Nat) : Nat :=
  (1 - m k + (oriented I rev k N P : Int)).toNat

def Protected (I : Intervals) (rev : Nat → Bool) (m : Nat → Int)
    (P N xs ys : List Nat) : Prop :=
  ∀ k, let p := oriented I rev k P N
       let n := oriented I rev k N P
       let u := oriented I rev k xs ys
       let v := oriented I rev k ys xs
       Safe (m k) (((u : Int)-v) :: freeDeltas (p-u) (n-v))

theorem protected_iff (I : Intervals) (rev : Nat → Bool) (m : Nat → Int)
    (P N xs ys : List Nat) (hp : P.Nodup) (hn : N.Nodup)
    (hx : Subpool P xs) (hy : Subpool N ys) :
    Protected I rev m P N xs ys ↔
      (∀ k, required I rev m P N k ≤ depth I k xs) ∧
      (∀ k, required I rev m P N k ≤ depth I k ys) := by
  unfold Protected
  rw [← forall_and]
  apply forall_congr'
  intro k
  have h₁ := depth_mono I k P xs hp hx
  have h₂ := depth_mono I k N ys hn hy
  simp only [sharp,low,free_low,required,oriented]
  split <;> omega

/-- Every strict two-endpoint system has a minimum safe coordinated selection.
    Choose the two distinct sign pools, with disjoint IDs for a physical union.
    The objective counts rows in both pools. Extend ignored k with a large margin. -/
theorem minimum_safe (I : Intervals) (rev : Nat → Bool) (m : Nat → Int)
    (P N : List Nat) (hp : P.Nodup) (hn : N.Nodup)
    (old : ∀ k, 1 ≤ m k)
    (latest : ∀ k, 1 ≤ m k + (oriented I rev k P N : Int) - oriented I rev k N P) :
    ∃ xs ys, Subpool P xs ∧ Subpool N ys ∧ Protected I rev m P N xs ys ∧
      ∀ u v, Subpool P u → Subpool N v → Protected I rev m P N u v →
        xs.length + ys.length ≤ u.length + v.length := by
  let d := required I rev m P N
  have fits (k) : d k ≤ depth I k P ∧ d k ≤ depth I k N := by
    have := old k
    have he := latest k
    simp only [d,required,oriented] at he ⊢
    cases h : rev k <;> simp [h] at he ⊢ <;> omega
  obtain ⟨xs,a⟩ := exists_trace I P d hp (fun k => (fits k).1)
  obtain ⟨ys,b⟩ := exists_trace I N d hn (fun k => (fits k).2)
  obtain ⟨dx,ax,cx⟩ := run_covers a
  obtain ⟨dy,ay,cy⟩ := run_covers b
  have hx : Subpool P xs := ⟨dx,ax⟩
  have hy : Subpool N ys := ⟨dy,ay⟩
  refine ⟨xs,ys,hx,hy,(protected_iff I rev m P N xs ys hp hn hx hy).mpr ⟨cx,cy⟩,?_⟩
  intro u v hu hv safe
  obtain ⟨cu,cv⟩ := (protected_iff I rev m P N u v hp hn hu hv).mp safe
  exact two_covers_minimum a b ⟨hu.1,hu.2,cu⟩ ⟨hv.1,hv.2,cv⟩

end VintageGuard

namespace VintageGuard

/- A batch ID function permits multiple independent batches. on determines which
   batches have become visible. Each changed row switches from zero to one. -/
abbrev Batching := Nat → Nat
def seen (b : Batching) (on : Nat → Bool) (x : Nat) : Int :=
  if on (b x) then 1 else 0

def EdgeSafe (b : Batching) (x y : Nat) : Prop :=
  ∀ on, 1 ≤ 1 + seen b on x - seen b on y

theorem edge_iff (b : Batching) (x y : Nat) : EdgeSafe b x y ↔ b x = b y := by
  constructor
  · intro h
    by_cases e : b x = b y
    · exact e
    · have hh := h (fun j => decide (j = b y))
      simp [seen,e] at hh
  · intro h on
    simp only [seen,h]
    omega

inductive Linked (R : Nat → Nat → Prop) : Nat → Nat → Prop where
  | refl (x) : Linked R x x
  | edge {x y} : R x y → Linked R x y
  | symm {x y} : Linked R x y → Linked R y x
  | trans {x y z} : Linked R x y → Linked R y z → Linked R x z

theorem component_iff (b : Batching) (R : Nat → Nat → Prop) :
    (∀ x y, R x y → EdgeSafe b x y) ↔ (∀ x y, Linked R x y → b x = b y) := by
  constructor
  · intro safe x y h
    induction h with
    | refl => rfl
    | @edge u v e => exact (edge_iff b u v).mp (safe u v e)
    | symm _ ih => exact ih.symm
    | trans _ _ h₁ h₂ => exact h₁.trans h₂
  · exact fun same x y e => (edge_iff b x y).mpr (same x y (.edge e))

/-- For 0 ≤ t < n, prefixes of size t+1 have the permanent hit in A
    and permanent miss in B, then x1,...,xt versus x2,...,x(t+1). -/
def prefixMargin (b : Batching) (on : Nat → Bool) (t : Nat) : Int :=
  1 + ((List.range t).map (fun i => seen b on (i+1))).sum -
      ((List.range t).map (fun i => seen b on (i+2))).sum

theorem sum_last (xs : List Int) (a : Int) : (xs ++ [a]).sum = xs.sum + a := by
  induction xs with
  | nil => simp
  | cons x xs ih => simp [ih,Int.add_assoc]

theorem telescope (b : Batching) (on : Nat → Bool) (t : Nat) :
    prefixMargin b on t = 1 + seen b on 1 - seen b on (t+1) := by
  induction t with
  | zero => simp [prefixMargin]
  | succ t ih =>
    unfold prefixMargin at ih ⊢
    rw [List.range_succ]
    simp only [List.map_append,List.map_singleton,sum_last]
    rw [show t + 1 + 1 = t + 2 by rfl]
    omega

theorem single_prefix (b : Batching) (t : Nat) :
    (∀ on, 1 ≤ prefixMargin b on t) ↔ b 1 = b (t+1) := by
  simp only [telescope]
  exact edge_iff b 1 (t+1)

/-- Two affected rows suffice at each nontrivial prefix separately.
    For arbitrary n the simultaneous constraints force n rows into one batch. -/
theorem star_forced (b : Batching) (n : Nat) :
    (∀ t, t < n → ∀ on, 1 ≤ prefixMargin b on t) ↔
      (∀ i, 1 ≤ i → i ≤ n → b 1 = b i) := by
  constructor
  · intro h i lo hi
    have hh := (single_prefix b (i-1)).mp (h (i-1) (by omega))
    rwa [Nat.sub_add_cancel lo] at hh
  · intro h t ht
    exact (single_prefix b t).mpr (h (t+1) (by omega) ht)

theorem two_suffice (t : Nat) :
    ∃ b : Batching, (∀ on, 1 ≤ prefixMargin b on t) ∧
      ∀ i j, b i = b j → i = j ∨ (i = 1 ∧ j = t+1) ∨ (j = 1 ∧ i = t+1) := by
  let b : Batching := fun i => if i = t+1 then 1 else i
  refine ⟨b, (single_prefix b t).mpr (by simp [b]), ?_⟩
  intro i j eq
  unfold b at eq
  split at eq <;> split at eq <;> omega

end VintageGuard

/- Audit every theorem in this file. -/
namespace VintageGuard
#print axioms rank_interval
#print axioms lower
#print axioms attained
#print axioms merge
#print axioms low_append
#print axioms sharp
#print axioms coarsen
#print axioms bundle_iff
#print axioms simultaneous
#print axioms enough
#print axioms swap_colours
#print axioms depth_perm
#print axioms positive
#print axioms run_covers
#print axioms greedy_optimal
#print axioms two_covers_minimum
#print axioms row_accounting
#print axioms accounting
#print axioms hidden_lower_bound
#print axioms conflict_test
#print axioms required_depth
#print axioms first_need
#print axioms choose_max
#print axioms exists_trace
#print axioms depth_mono
#print axioms free_low
#print axioms protected_iff
#print axioms minimum_safe
#print axioms edge_iff
#print axioms component_iff
#print axioms sum_last
#print axioms telescope
#print axioms single_prefix
#print axioms star_forced
#print axioms two_suffice
end VintageGuard
