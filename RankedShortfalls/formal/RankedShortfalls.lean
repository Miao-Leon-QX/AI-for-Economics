import Mathlib.Tactic.NormNum
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Data.Fin.VecNotation
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FinCases

/-!
# Joint bounds for shortfall payments with ordered groups
Qixin Miao, December 2026
OpenAI Codex assisted with proof development and implementation.

The model concerns finite weighted populations. Benchmarks lie within the
respective group intervals. The list recursion permits ties and zero moments.
-/

namespace RankedShortfalls
open Finset
set_option autoImplicit false

/-- Weighted support, mean shortfall, and mean excess about the benchmark b. -/
def Sample (l h b u v : ℝ) : Prop :=
  ∃ (n : ℕ) (w z : Fin n → ℝ), (∀ i, 0 ≤ w i ∧ l ≤ z i ∧ z i ≤ h) ∧
    (∑ i, w i) = 1 ∧ (∑ i, w i * max (b - z i) 0) = u ∧
    (∑ i, w i * max (z i - b) 0) = v

theorem mean_balance {n : ℕ} (w z : Fin n → ℝ) (b : ℝ) (hw : (∑ i, w i) = 1) :
    (∑ i, w i * z i) =
    b + (∑ i, w i * max (z i - b) 0) - ∑ i, w i * max (b - z i) 0 := by
  have hb : b = ∑ i, w i * b := by rw [← sum_mul, hw, one_mul]
  conv => rhs; lhs; lhs; rw [hb]
  rw [← sum_add_distrib, ← sum_sub_distrib]
  refine sum_congr rfl fun i _ => ?_
  rcases le_total (z i) b with h|h
  · rw [max_eq_right (sub_nonpos.mpr h),max_eq_left (sub_nonneg.mpr h)]
    ring
  · rw [max_eq_left (sub_nonneg.mpr h),max_eq_right (sub_nonpos.mpr h)]
    ring

def Box (d t u v : ℝ) : Prop := u ≤ d ∧ v ≤ t ∧ t*u+d*v ≤ d*t

theorem bounds {l h b u v : ℝ} (lo : l ≤ b) (hi : b ≤ h) (a : Sample l h b u v) :
    Box (b-l) (h-b) u v := by
  obtain ⟨n,w,z,hz,hw,rfl,rfl⟩ := a
  have avg (g : Fin n → ℝ) (c : ℝ) (le : ∀ i, g i ≤ c) : (∑ i, w i*g i) ≤ c := by
    calc
      _ ≤ ∑ i, w i*c := sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (le i) (hz i).1
      _ = _ := by rw [← sum_mul,hw,one_mul]
  refine ⟨avg _ _ (fun i => max_le (by linarith [(hz i).2.1]) (by linarith)),
    avg _ _ (fun i => max_le (by linarith [(hz i).2.2]) (by linarith)),?_⟩
  rw [mul_sum,mul_sum,← sum_add_distrib]
  have q (i : Fin n) : (h-b)*max (b-z i) 0 + (b-l)*max (z i-b) 0 ≤ (b-l)*(h-b) := by
    rcases le_total (z i) b with h'|h'
    · rw [max_eq_right (sub_nonpos.mpr h'),max_eq_left (sub_nonneg.mpr h')]
      nlinarith [mul_nonneg (sub_nonneg.mpr hi) (sub_nonneg.mpr (hz i).2.1)]
    · rw [max_eq_left (sub_nonneg.mpr h'),max_eq_right (sub_nonpos.mpr h')]
      nlinarith [mul_nonneg (sub_nonneg.mpr lo) (sub_nonneg.mpr (hz i).2.2)]
  refine le_trans (le_of_eq ?_) (avg _ _ q)
  exact sum_congr rfl fun i _ => by ring

/-- A feasible pair can be realized at the two endpoints and the benchmark. -/
theorem realize {l h b u v : ℝ} (hu : 0 ≤ u) (hv : 0 ≤ v)
    (B : Box (b-l) (h-b) u v) : Sample l h b u v := by
  obtain ⟨a,c,g⟩ := B
  have dlo : 0 ≤ b-l := hu.trans a
  have dhi : 0 ≤ h-b := hv.trans c
  let p := u/(b-l)
  let q := v/(h-b)
  have hp : 0 ≤ p := div_nonneg hu dlo
  have hq : 0 ≤ q := div_nonneg hv dhi
  have h1 : p * (b-l) = u := by
    by_cases h0 : b-l=0
    · rw [h0,mul_zero]; linarith
    exact div_mul_cancel₀ _ h0
  have h2 : q * (h-b) = v := by
    by_cases h0 : h-b=0
    · rw [h0,mul_zero]; linarith
    exact div_mul_cancel₀ _ h0
  have ht : p+q ≤ 1 := by
    unfold p q
    rcases dlo.eq_or_lt with e|e
    · rw [← e, div_zero,zero_add]
      rcases dhi.eq_or_lt with k|k
      · rw [← k,div_zero]; norm_num
      · exact (div_le_iff₀ k).mpr (by linarith)
    rcases dhi.eq_or_lt with k|k
    · rw [← k,div_zero,add_zero]
      exact (div_le_iff₀ e).mpr (by linarith)
    field_simp
    nlinarith
  refine ⟨3,![p,q,1-(p+q)],![l,h,b],?_,?_,?_,?_⟩
  · intro i
    fin_cases i <;> simp <;> (repeat' apply And.intro) <;> linarith
  · simp [Fin.sum_univ_succ]
    ring
  · simp [Fin.sum_univ_succ, max_eq_left dlo, max_eq_right (show b-h ≤ 0 by linarith), h1]
  · simp [Fin.sum_univ_succ, max_eq_left dhi, max_eq_right (show l-b ≤ 0 by linarith), h2]

theorem one_cell_test {d t p q : ℝ} (B : Box d t (p^2) (q^2)) (x y : ℝ) :
    0 ≤ d*x^2 + t*y^2 - (p*x+q*y)^2 := by
  obtain ⟨a,b,c⟩ := B
  rcases a.eq_or_lt with e|e
  · have pq : p*q = 0 := by
      rw [← e] at c
      apply sq_eq_zero_iff.mp
      nlinarith [sq_nonneg (p*q)]
    have h := mul_nonneg (sub_nonneg.mpr b) (sq_nonneg y)
    rw [← e]
    nlinarith [congrArg (fun u => u*x*y) pq]
  · apply nonneg_of_mul_nonneg_right _ (sub_pos.mpr e)
    have V : (d-p^2)*(d*x^2 + t*y^2 - (p*x+q*y)^2) =
        ((d-p^2)*x-p*q*y)^2+(d*t-(t*p^2+d*q^2))*y^2 := by ring
    rw [V]
    exact add_nonneg (sq_nonneg _) (mul_nonneg (sub_nonneg.mpr c) (sq_nonneg _))

structure Cell where
  b : ℝ
  p : ℝ
  q : ℝ

/-- Each cell reports two one-sided moments p² and q² about b. Consecutive
support intervals share the cut. The final interval may have unused space. -/
def Fits (l r : ℝ) : List Cell → Prop
  | [] => l ≤ r
  | a :: s => ∃ c : ℝ, l ≤ a.b ∧ a.b ≤ c ∧ Sample l c a.b (a.p^2) (a.q^2) ∧ Fits c r s

def energy (l r : ℝ) : List Cell → ℝ → (ℕ → ℝ) → ℝ
  | [], x, _ => (r-l)*x^2
  | a :: s, x, y => (a.b-l)*x^2 - (a.p*x+a.q*y 0)^2 +
      energy a.b r s (y 0) (fun i => y (i+1))

def Safe (l r : ℝ) (s : List Cell) := ∀ (x : ℝ) (y : ℕ → ℝ), 0 ≤ energy l r s x y

theorem shift (l m r : ℝ) (s : List Cell) (x : ℝ) (y : ℕ → ℝ) :
    energy l r s x y = (m-l)*x^2 + energy m r s x y := by
  cases s <;> rw [energy,energy] <;> ring

theorem necessary {l r : ℝ} {s : List Cell} (H : Fits l r s) : Safe l r s := by
  induction s generalizing l with
  | nil =>
    intro x _
    exact mul_nonneg (sub_nonneg.mpr H) (sq_nonneg x)
  | cons a s ih =>
    obtain ⟨c,hl,hc,h,H'⟩ := H
    intro x y
    rw [energy,shift a.b c]
    have K := one_cell_test (bounds hl hc h) x (y 0)
    have G := ih H' (y 0) (fun i => y (i+1))
    linarith

/-- Left-to-right elimination. A zero diagonal is permitted exactly when
the cross term also vanishes. Lean uses division by zero equal to zero. -/
def pivot (l : ℝ) (a : Cell) := a.b-l-a.p^2
def Good (l : ℝ) (a : Cell) : Prop :=
  0 ≤ pivot l a ∧ (pivot l a = 0 → a.p*a.q = 0)
noncomputable def slope (l : ℝ) (a : Cell) := a.p*a.q / pivot l a
noncomputable def cut (l : ℝ) (a : Cell) := a.b + a.q^2 + pivot l a * slope l a ^ 2
def Scan (l r : ℝ) : List Cell → Prop
  | [] => l ≤ r
  | a :: s => Good l a ∧ Scan (cut l a) r s

theorem zero_energy (l r : ℝ) (s : List Cell) : energy l r s 0 (fun _ => 0) = 0 := by
  induction s generalizing l with
  | nil => simp [energy]
  | cons a s ih => simp [energy,ih]

theorem pivot_test {l r : ℝ} {a : Cell} {s : List Cell} (H : Safe l r (a::s)) :
    Good l a := by
  constructor
  · have h := H 1 (fun _ => 0)
    rw [energy,zero_energy] at h
    unfold pivot
    simpa using h
  · intro hd
    unfold pivot at hd
    let y : ℕ → ℝ := fun _ => 1
    let K := energy a.b r s 1 y - a.q^2
    have aux (x : ℝ) : 0 ≤ K - 2*x*(a.p*a.q) := by
      have h := H x y
      rw [energy] at h
      change 0 ≤ (a.b-l)*x^2 - (a.p*x+a.q*1)^2 + energy a.b r s 1 y at h
      unfold K
      rw [sub_eq_zero.mp hd] at h
      linarith
    by_contra hn
    have bad := aux ((K+1)/(a.p*a.q))
    rw [mul_assoc,div_mul_cancel₀ _ hn] at bad
    linarith [aux 0]

theorem slope_id {l : ℝ} {a : Cell} (h : Good l a) :
    pivot l a * slope l a = a.p*a.q := by
  unfold slope
  by_cases e : pivot l a = 0
  · rw [e,zero_mul,h.2 e]
  exact mul_div_cancel₀ _ e

theorem cut_box {l : ℝ} {a : Cell} (h : Good l a) :
    Box (a.b-l) (cut l a-a.b) (a.p^2) (a.q^2) := by
  have d : a.b-l = pivot l a+a.p^2 := by unfold pivot; ring
  have t : cut l a-a.b = a.q^2 + pivot l a * slope l a ^ 2 := by unfold cut; ring
  rw [d,t]
  refine ⟨le_add_of_nonneg_left h.1,le_add_of_nonneg_right (mul_nonneg h.1 (sq_nonneg _)),?_⟩
  have e := congrArg (fun z : ℝ => z^2) (slope_id h)
  linarith

theorem residual {l r : ℝ} {a : Cell} {s : List Cell} (h : Good l a)
    (x z : ℝ) (y : ℕ → ℝ) :
    energy l r (a::s) x (fun | 0 => z | i+1 => y i) =
    pivot l a*(x-slope l a*z)^2 + energy (cut l a) r s z y := by
  rw [energy]
  change (a.b-l)*x^2 - (a.p*x+a.q*z)^2 + energy a.b r s z y = _
  rw [shift a.b (cut l a)]
  have d : a.b-l = pivot l a + a.p^2 := by unfold pivot; ring
  rw [d]
  unfold cut
  have f := congrArg (fun v : ℝ => v*x*z) (slope_id h)
  linarith

theorem safe_scan {l r : ℝ} {s : List Cell} (H : Safe l r s) : Scan l r s := by
  induction s generalizing l with
  | nil =>
    have q := H 1 (fun _ => 0)
    simpa [energy,Scan] using q
  | cons a s ih =>
    have h := pivot_test H
    refine ⟨h,ih ?_⟩
    intro z y
    have q := H (slope l a*z) (fun | 0 => z | i+1 => y i)
    rw [residual h] at q
    simpa using q

theorem scan_fits {l r : ℝ} {s : List Cell} (H : Scan l r s) : Fits l r s := by
  induction s generalizing l with
  | nil => exact H
  | cons a s ih =>
    rw [Scan] at H
    have b := cut_box H.1
    exact ⟨_,by linarith [b.1,sq_nonneg a.p],by linarith [b.2.1,sq_nonneg a.q],
      realize (sq_nonneg _) (sq_nonneg _) b,ih H.2⟩

theorem joint_iff (l r : ℝ) (s : List Cell) : Fits l r s ↔ Safe l r s :=
  ⟨necessary,fun h => scan_fits (safe_scan h)⟩

theorem scan_iff (l r : ℝ) (s : List Cell) : Scan l r s ↔ Fits l r s :=
  ⟨scan_fits,fun h => safe_scan (necessary h)⟩


/-! Stability of the hidden cuts in the mean-centered case. -/

/-- Records the actual cuts rather than existentially eliminating them. -/
def Route (l r : ℝ) : List Cell → List ℝ → Prop
  | [], [] => l ≤ r
  | a :: s, c :: cs => a.p = a.q ∧ l ≤ a.b ∧ a.b ≤ c ∧
      Sample l c a.b (a.p^2) (a.q^2) ∧ Route c r s cs
  | _, _ => False

theorem route_fits {l r : ℝ} {s : List Cell} {cs : List ℝ} (h : Route l r s cs) :
    Fits l r s := by
  induction s generalizing cs l with
  | nil => cases cs with
    | nil => exact h
    | cons => exact False.elim h
  | cons a s ih =>
    cases cs with
    | nil => exact False.elim h
    | cons c cs =>
      obtain ⟨_,u,v,w,t⟩ := h
      exact ⟨c,u,v,w,ih t⟩

theorem has_route {l r : ℝ} {s : List Cell} (h : Fits l r s)
    (hc : ∀ a ∈ s, a.p = a.q) : ∃ cs, Route l r s cs := by
  induction s generalizing l with
  | nil => exact ⟨[],h⟩
  | cons a s ih =>
    obtain ⟨c,u,v,g,t⟩ := h
    obtain ⟨cs,b⟩ := ih t (fun x hx => hc x (List.mem_cons_of_mem _ hx))
    exact ⟨c::cs,hc a (by simp),u,v,g,b⟩

/-- The mismatch in a single crossing of a hidden cut. -/
theorem defect_identity (d t u x y : ℝ) :
    (d+t)*(d*x^2+t*y^2-u*(x+y)^2) =
      (d*x-t*y)^2+(d*t-(d+t)*u)*(x+y)^2 := by ring

theorem join_errors {a b p q e f : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hp : 0 ≤ p)
    (hq : 0 ≤ q) (he : e^2 ≤ a*p) (hf : f^2 ≤ b*q) :
    (e+f)^2 ≤ (a+b)*(p+q) := by
  have h := mul_le_mul he hf (sq_nonneg f) (mul_nonneg ha hp)
  have h1 : (2*e*f)^2 ≤ (a*q+b*p)^2 := by nlinarith only [h,sq_nonneg (a*q-b*p)]
  have h2 : 0 ≤ a*q+b*p := add_nonneg (mul_nonneg ha hq) (mul_nonneg hb hp)
  have h3 : 2*e*f ≤ a*q+b*p := by
    by_contra! g
    nlinarith only [h1,h2,g]
  linarith

/-- The prediction at the next boundary is b(x+y)-v. Every prefix is tested. -/
def Controlled (L B v x : ℝ) (y : ℕ → ℝ) : List Cell → List ℝ → Prop
  | [], [] => True
  | a::s, c::cs =>
    let next := a.b*(x+y 0)-v
    (c*y 0-next)^2 ≤ (c-L)*B ∧
      Controlled L B next (y 0) (fun i => y (i+1)) s cs
  | _, _ => False

theorem transport {L l r B P v x : ℝ} {y : ℕ → ℝ} {s : List Cell} {cs : List ℝ}
    (h : Route l r s cs) (hL : L ≤ l) (hp : 0 ≤ P)
    (he : (l*x-v)^2 ≤ (l-L)*P) (hb : P + energy l r s x y ≤ B) :
    Controlled L B v x y s cs := by
  induction s generalizing l P v x y cs with
  | nil =>
    cases cs with
    | nil => trivial
    | cons => exact False.elim h
  | cons a s ih =>
    cases cs with
    | nil => exact False.elim h
    | cons c cs =>
      obtain ⟨eq,u,g,H,t⟩ := h
      have K := bounds u g H
      let D := (a.b-l)*x^2+(c-a.b)*(y 0)^2-(a.p*x+a.q*y 0)^2
      have nd : 0 ≤ D := one_cell_test K x (y 0)
      have E : energy l r (a::s) x y = D + energy c r s (y 0) (fun i => y (i+1)) := by
        rw [energy,shift a.b c]
        unfold D
        ring
      rw [E,← add_assoc] at hb
      have hc : l ≤ c := u.trans g
      have step : ((a.b-l)*x-(c-a.b)*y 0)^2 ≤ (c-l)*D := by
        have J := K.2.2
        rw [← eq] at J
        have pos : 0 ≤ (a.b-l)*(c-a.b)-((a.b-l)+(c-a.b))*a.p^2 := by linarith
        unfold D
        rw [← eq,← mul_add,mul_pow]
        have id := defect_identity (a.b-l) (c-a.b) (a.p^2) x (y 0)
        have z := mul_nonneg pos (sq_nonneg (x+y 0))
        linarith only [id,z]
      have q := join_errors (sub_nonneg.mpr hL) (sub_nonneg.mpr hc) hp nd he step
      have f : (c*y 0-(a.b*(x+y 0)-v))^2 ≤ (c-L)*(P+D) := by linarith only [q]
      have b : P+D ≤ B := by
        have k := necessary (route_fits t) (y 0) (fun i => y (i+1))
        linarith
      exact ⟨f.trans (mul_le_mul_of_nonneg_left b (sub_nonneg.mpr (hL.trans hc))),
        ih t (hL.trans hc) (add_nonneg hp nd) f hb⟩

theorem cut_stability {l r : ℝ} {s : List Cell} {cs : List ℝ} (h : Route l r s cs)
    (x : ℝ) (y : ℕ → ℝ) : Controlled l (energy l r s x y) (l*x) x y s cs := by
  apply transport (P:=0) h le_rfl le_rfl <;> simp


/-! A sharp common fraction for the three interior quintiles. The parameters
a, b, c, d are adjacent mean differences. Coordinates are translated so the
lowest group mean is zero. -/
noncomputable section

def centered (m u : ℝ) : Cell := ⟨m,Real.sqrt u,Real.sqrt u⟩
def triple (a b c u v w : ℝ) := [centered a u,centered (a+b) v,centered (a+b+c) w]

theorem in_box {l m r u : ℝ} (hu : 0 ≤ u) {s : List Cell} :
    Fits l r (centered m u :: s) ↔ ∃ h, Box (m-l) (h-m) u u ∧ Fits h r s := by
  rw [Fits]
  simp only [centered,Real.sq_sqrt hu]
  constructor
  · rintro ⟨h,h1,h2,H,T⟩
    exact ⟨h,bounds h1 h2 H,T⟩
  · rintro ⟨h,H,T⟩
    exact ⟨h,by linarith [H.1],by linarith [H.2.1],realize hu hu H,T⟩

theorem widen {x y u X Y : ℝ} (B : Box x y u u) (hx : x ≤ X) (hy : y ≤ Y) :
    Box X Y u u := by
  obtain ⟨l,r,w⟩ := B
  refine ⟨l.trans hx,r.trans hy,?_⟩
  nlinarith only [w,mul_nonneg (sub_nonneg.mpr hx) (sub_nonneg.mpr r),
    mul_nonneg (sub_nonneg.mpr hy) (sub_nonneg.mpr (l.trans hx))]

theorem lower_target {x y u v : ℝ} (H : Box x y u u) (hv : 0 ≤ v) (h : v ≤ u) :
    Box x y v v := by
  obtain ⟨l,r,w⟩ := H
  exact ⟨h.trans l,h.trans r,le_trans (add_le_add
    (mul_le_mul_of_nonneg_left h (by linarith)) (mul_le_mul_of_nonneg_left h (by linarith))) w⟩

theorem swap_box {x y u : ℝ} : Box x y u u ↔ Box y x u u := by
  unfold Box
  rw [add_comm (y*u),mul_comm x y]
  exact and_left_comm

theorem triple_box {a b c d u v w : ℝ} (hu : 0 ≤ u) (hv : 0 ≤ v) (hw : 0 ≤ w) :
    Fits 0 (a+b+c+d) (triple a b c u v w) ↔
    ∃ x y, Box a (b-x) u u ∧ Box x y v v ∧ Box d (c-y) w w := by
  unfold triple
  simp only [in_box hu,in_box hv,in_box hw,sub_zero]
  constructor
  · rintro ⟨h,H,k,K,j,J,F⟩
    change j ≤ a+b+c+d at F
    refine ⟨a+b-h,k-(a+b),?_,K,?_⟩
    · rwa [show b-(a+b-h)=h-a by ring]
    · rw [swap_box,show c-(k-(a+b))=a+b+c-k by ring]
      exact widen J le_rfl (by linarith)
  · rintro ⟨x,y,H,K,J⟩
    refine ⟨a+b-x,?_,a+b+y,?_,a+b+c+d,?_,le_rfl⟩
    · rwa [show a+b-x-a=b-x by ring]
    · rwa [show a+b-(a+b-x)=x by ring,show a+b+y-(a+b)=y by ring]
    · rw [show a+b+c-(a+b+y)=c-y by ring,show a+b+c+d-(a+b+c)=d by ring]
      exact swap_box.mp J

def cap (a b : ℝ) := a*b/(a+b)
def remain (a b t : ℝ) := b*(a+b)*(1-t)/(a+(1-t)*b)
def coupling (a b c d : ℝ) := a*c/((a+b)*(b+c)) + b*d/((b+c)*(c+d))
def limitFraction (a b c d : ℝ) := 1 / (1+Real.sqrt (coupling a b c d))
def common (a b c d t : ℝ) := Fits 0 (a+b+c+d)
  (triple a b c (t*cap a b) (t*cap b c) (t*cap d c))

theorem cap_pos {a b : ℝ} (ha : 0 < a) (hb : 0 < b) : 0 < cap a b := by
  unfold cap
  positivity

theorem pointwise {a b u : ℝ} (ha : 0 < a) (hb : 0 < b) :
    Box a b u u ↔ u ≤ cap a b := by
  unfold cap
  rw [le_div_iff₀ (by positivity : 0 < a+b)]
  constructor
  · intro h
    linarith [h.2.2]
  · intro h
    have x : u ≤ a := by
      by_contra! e
      nlinarith [mul_pos (sub_pos.mpr e) (add_pos ha hb)]
    have y : u ≤ b := by
      by_contra! e
      nlinarith [mul_pos (sub_pos.mpr e) (add_pos ha hb)]
    exact ⟨x,y,by linarith⟩

theorem slack_iff {a b t x : ℝ} (ha : 0 < a) (hb : 0 < b) (ht : t ≤ 1) :
    Box a (b-x) (t*cap a b) (t*cap a b) ↔ x ≤ remain a b t := by
  have e : 0 < a+(1-t)*b := add_pos_of_pos_of_nonneg ha
    (mul_nonneg (sub_nonneg.mpr ht) hb.le)
  let z := t*cap a b
  have p : 0 < a-z := by
    unfold z cap
    apply sub_pos.mpr
    field_simp
    nlinarith [mul_le_mul_of_nonneg_right ht hb.le]
  have eq : (a-z)*(b-remain a b t)=a*z := by
    unfold remain z cap
    generalize hden : a+(1-t)*b = den at e ⊢
    field_simp
    rw [← hden]
    ring
  change Box a (b-x) z z ↔ _
  constructor
  · intro H
    apply le_of_mul_le_mul_left _ p
    linarith [H.2.2]
  · intro g
    have j := mul_le_mul_of_nonneg_left g p.le
    have k : z ≤ b-x := by
      apply le_of_mul_le_mul_left _ p
      nlinarith only [j,eq,sq_nonneg z]
    exact ⟨by linarith,k,by linarith⟩


theorem common_down {a b c d t z : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (hz : 0 ≤ z) (h : z ≤ t) (H : common a b c d t) :
    common a b c d z := by
  have aux (e f : ℝ) (i : 0 < e) (j : 0 < f) : 0 ≤ z*cap e f :=
    mul_nonneg hz (cap_pos i j).le
  have aux' (e f : ℝ) (i : 0 < e) (j : 0 < f) : 0 ≤ t*cap e f :=
    mul_nonneg (hz.trans h) (cap_pos i j).le
  obtain ⟨x,y,l,m,r⟩ := (triple_box (aux' _ _ ha hb) (aux' _ _ hb hc) (aux' _ _ hd hc)).mp H
  exact (triple_box (aux _ _ ha hb) (aux _ _ hb hc) (aux _ _ hd hc)).mpr
    ⟨x,y,lower_target l (aux _ _ ha hb) (mul_le_mul_of_nonneg_right h (cap_pos ha hb).le),
      lower_target m (aux _ _ hb hc) (mul_le_mul_of_nonneg_right h (cap_pos hb hc).le),
      lower_target r (aux _ _ hd hc) (mul_le_mul_of_nonneg_right h (cap_pos hd hc).le)⟩

theorem common_strict {a b c d t : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (H : common a b c d t) : t < 1 := by
  by_contra! e
  have h := common_down ha hb hc hd zero_le_one e H
  obtain ⟨x,_,l,m,_⟩ := (triple_box (by simpa using (cap_pos ha hb).le : 0 ≤ 1*cap a b)
    (by simpa using (cap_pos hb hc).le : 0 ≤ 1*cap b c)
    (by simpa using (cap_pos hd hc).le : 0 ≤ 1*cap d c)).mp h
  have y := (slack_iff ha hb le_rfl).mp l
  simp [remain] at y
  linarith [m.1,cap_pos hb hc]

theorem common_test {a b c d t : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (ht : 0 ≤ t) (ht' : t ≤ 1) :
    common a b c d t ↔
    Box (remain a b t) (remain d c t) (t*cap b c) (t*cap b c) := by
  unfold common
  rw [triple_box (mul_nonneg ht (cap_pos ha hb).le) (mul_nonneg ht (cap_pos hb hc).le)
    (mul_nonneg ht (cap_pos hd hc).le)]
  constructor
  · rintro ⟨x,y,l,m,r⟩
    exact widen m ((slack_iff ha hb ht').mp l) ((slack_iff hd hc ht').mp r)
  · intro m
    exact ⟨_,_,(slack_iff ha hb ht').mpr le_rfl,m,(slack_iff hd hc ht').mpr le_rfl⟩

theorem remain_pos {a b t : ℝ} (ha : 0 < a) (hb : 0 < b) (ht : t < 1) :
    0 < remain a b t := by
  unfold remain
  have h := sub_pos.mpr ht
  positivity

theorem reciprocal_cap {x y u : ℝ} (hx : 0 < x) (hy : 0 < y) :
    u ≤ cap x y ↔ u*(1/x+1/y) ≤ 1 := by
  unfold cap
  field_simp
  constructor <;> intro h <;> linarith

theorem reciprocal_remain {a b t : ℝ} (ha : 0 < a) (hb : 0 < b) (ht : t < 1) :
    1/(remain a b t)*(1-t) = 1/b-t/(a+b) := by
  unfold remain
  have h := sub_pos.mpr ht
  have e : 0 < a+(1-t)*b := by positivity
  field_simp [e.ne', h.ne']
  ring

theorem central_identity {a b c d t : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (ht : t < 1) :
    (1-t)*(1 - t*cap b c*(1/(remain a b t)+1/(remain d c t))) =
    (1-t)^2-t^2*coupling a b c d := by
  rw [mul_sub, mul_one, mul_comm (1-t) (t*cap b c * _), mul_assoc (t*cap b c),
    add_mul, reciprocal_remain ha hb ht,reciprocal_remain hd hc ht]
  unfold cap coupling
  field_simp
  ring

theorem three_threshold {a b c d t : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (ht : 0 ≤ t) :
    common a b c d t ↔ t ≤ limitFraction a b c d := by
  have hψ : 0 < coupling a b c d := by unfold coupling; positivity
  have hρ := Real.sqrt_pos.mpr hψ
  have hden := add_pos zero_lt_one hρ
  have hlim : limitFraction a b c d < 1 := by
    unfold limitFraction
    rw [div_lt_iff₀ hden]
    linarith
  by_cases e : t < 1
  · have hx := remain_pos ha hb e
    have hy := remain_pos hd hc e
    rw [common_test ha hb hc hd ht e.le,pointwise hx hy,reciprocal_cap hx hy]
    have h := central_identity ha hb hc hd e
    rw [← sub_nonneg,← mul_nonneg_iff_of_pos_left (sub_pos.mpr e),h,sub_nonneg]
    rw [← Real.sq_sqrt hψ.le,← mul_pow,sq_le_sq₀ (mul_nonneg ht hρ.le) (sub_pos.mpr e).le]
    unfold limitFraction
    rw [le_div_iff₀ hden]
    constructor <;> intro z <;> linarith
  · exact iff_of_false (fun H => e (common_strict ha hb hc hd H)) (fun H => e (lt_of_le_of_lt H hlim))


/-- The same threshold governs simultaneous lower requirements on the
three payments. Individual payments can exceed the common requirement. -/
def AtLeast (a b c d t : ℝ) : Prop :=
  ∃ u v w, t*cap a b ≤ u ∧ t*cap b c ≤ v ∧ t*cap d c ≤ w ∧
    Fits 0 (a+b+c+d) (triple a b c u v w)

theorem simultaneous_iff {a b c d t : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) (ht : 0 ≤ t) :
    AtLeast a b c d t ↔ t ≤ limitFraction a b c d := by
  rw [← three_threshold ha hb hc hd ht]
  constructor
  · rintro ⟨u,v,w,hu,hv,hw,H⟩
    have l := mul_nonneg ht (cap_pos ha hb).le
    have m := mul_nonneg ht (cap_pos hb hc).le
    have r := mul_nonneg ht (cap_pos hd hc).le
    obtain ⟨x,y,L,M,R⟩ := (triple_box (l.trans hu) (m.trans hv) (r.trans hw)).mp H
    exact (triple_box l m r).mpr ⟨x,y,lower_target L l hu,lower_target M m hv,lower_target R r hw⟩
  · intro H
    exact ⟨_,_,_,le_rfl,le_rfl,le_rfl,H⟩

theorem coupling_complement {a b c d : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) :
    1 - coupling a b c d = b*c*(a+b+c+d)/((a+b)*(b+c)*(c+d)) := by
  unfold coupling
  field_simp
  ring

theorem fraction_range {a b c d : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hd : 0 < d) :
    1/2 < limitFraction a b c d ∧ limitFraction a b c d < 1 := by
  have hψ : 0 < coupling a b c d := by unfold coupling; positivity
  have g : 0 < 1 - coupling a b c d := by rw [coupling_complement ha hb hc hd]; positivity
  have hρ := Real.sqrt_pos.mpr hψ
  have hden := add_pos zero_lt_one hρ
  have e : Real.sqrt (coupling a b c d) < 1 := by
    nlinarith [Real.sq_sqrt hψ.le]
  unfold limitFraction
  rw [lt_div_iff₀ hden,div_lt_iff₀ hden]
  constructor <;> linarith

theorem attained {a b c d : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) :
    common a b c d (limitFraction a b c d) :=
  (three_threshold ha hb hc hd (by linarith [(fraction_range ha hb hc hd).1])).mpr le_rfl

/-- Unit gaps. Each separate upper limit is 1/2. Any two requirements at
3/10 are possible with the remaining group degenerate. All three fail. -/
theorem pairs_do_not_suffice :
    Fits 0 4 (triple 1 1 1 (3/10) (3/10) 0) ∧
    Fits 0 4 (triple 1 1 1 (3/10) 0 (3/10)) ∧
    Fits 0 4 (triple 1 1 1 0 (3/10) (3/10)) ∧
    ¬ AtLeast 1 1 1 1 (3/5) := by
  have g (u v w : ℝ) (hu : 0 ≤ u) (hv : 0 ≤ v) (hw : 0 ≤ w) :
      Fits 0 4 (triple 1 1 1 u v w) ↔
        ∃ x y, Box 1 (1-x) u u ∧ Box x y v v ∧ Box 1 (1-y) w w := by
    simpa only [show (1:ℝ)+1+1+1=4 by norm_num] using
      (triple_box (a:=1) (b:=1) (c:=1) (d:=1) hu hv hw)
  refine ⟨(g _ _ _ (by norm_num) (by norm_num) le_rfl).mpr ⟨1/2,1,by norm_num [Box]⟩,
    (g _ _ _ (by norm_num) le_rfl (by norm_num)).mpr ⟨1/2,1/2,by norm_num [Box]⟩,
    (g _ _ _ le_rfl (by norm_num) (by norm_num)).mpr ⟨1,1/2,by norm_num [Box]⟩,?_⟩
  rw [simultaneous_iff zero_lt_one zero_lt_one zero_lt_one zero_lt_one (by norm_num),
    ← three_threshold zero_lt_one zero_lt_one zero_lt_one zero_lt_one (by norm_num),
    common_test zero_lt_one zero_lt_one zero_lt_one zero_lt_one (by norm_num) (by norm_num)]
  norm_num [Box,remain,cap]

end


/-! For an economy-wide income floor b, collapse each group to its mean.
Only a straddling group can contribute to the gap in the required budget. -/

def below {n : ℕ} (w z : Fin n → ℝ) (b : ℝ) := ∑ i, w i * max (b-z i) 0
def above {n : ℕ} (w z : Fin n → ℝ) (b : ℝ) := ∑ i, w i * max (z i-b) 0

theorem collapse_gap {n : ℕ} (w z : Fin n → ℝ) (b : ℝ) (hw : (∑ i, w i)=1) :
    below w z b - max (b-∑ i, w i*z i) 0 = min (below w z b) (above w z b) := by
  rw [mean_balance w z b hw]
  change below w z b - max (b-(b+above w z b-below w z b)) 0 = _
  rcases le_total (below w z b) (above w z b) with h|h
  · rw [min_eq_left h,max_eq_right (by linarith)]; ring
  · rw [min_eq_right h,max_eq_left (by linarith)]; ring

theorem budget_gap {N : ℕ} (k : Fin N) (n : Fin N → ℕ)
    (w z : (i : Fin N) → Fin (n i) → ℝ) (mass : Fin N → ℝ) (b : ℝ)
    (hw : ∀ i, (∑ j, w i j)=1) (hp : ∀ i j, 0 ≤ w i j)
    (h : ∀ i, i ≠ k → (∀ j, z i j ≤ b) ∨ (∀ j, b ≤ z i j)) :
    (∑ i, mass i * below (w i) (z i) b) -
    (∑ i, mass i * max (b-∑ j, w i j*z i j) 0) =
    mass k * min (below (w k) (z k) b) (above (w k) (z k) b) := by
  rw [← sum_sub_distrib, sum_eq_single k]
  · rw [← mul_sub,collapse_gap _ _ _ (hw k)]
  · intro i _hik hik
    rw [← mul_sub,collapse_gap _ _ _ (hw i)]
    have nonneg : 0 ≤ below (w i) (z i) b ∧ 0 ≤ above (w i) (z i) b := by
      constructor <;> exact sum_nonneg fun j _ => mul_nonneg (hp i j) (le_max_right _ _)
    rcases h i hik with h'|h'
    · have f : above (w i) (z i) b = 0 :=
        sum_eq_zero fun j _ => by rw [max_eq_right (sub_nonpos.mpr (h' j)),mul_zero]
      rw [f,min_eq_right nonneg.1,mul_zero]
    · have f : below (w i) (z i) b = 0 :=
        sum_eq_zero fun j _ => by rw [max_eq_right (sub_nonpos.mpr (h' j)),mul_zero]
      rw [f,min_eq_left nonneg.2,mul_zero]
  · simp

end RankedShortfalls
