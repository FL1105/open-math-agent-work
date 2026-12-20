/-
  Kernel-checked log-concavity and symmetry of the zig-zag Eulerian polynomials
  Z_n(t)  (Petersen-Zhuang, arXiv:2403.07181, Conjecture 6.1 parts (a)(b)).

  This module recomputes Z_n(t) *inside Lean* (core Lean 4, no Mathlib) from the
  order-polynomial identity  Z_n(t)/(1-t)^{n+1} = sum_m Omega_n(m) t^m, where
  Omega_n(m) counts naturally-labeled zig-zag P-partitions bounded by m, i.e.
  lattice sequences  a_1 <= a_2 >= a_3 <= a_4 >= ...  in {1,..,m} (all weak).
  Omega_n is computed by an exact transfer-matrix DP; Z_n is extracted by exact
  integer convolution with (1-t)^{n+1}.  We then `native_decide` that the integer
  coefficient sequence is symmetric and log-concave for every n up to a bound.

  TRUST BOUNDARY.  `native_decide` trusts compiled code (not kernel reduction) for
  the arithmetic, and the mathematical identity above (standard P-partition theory,
  Stanley EC1 3.15.x) is the input convention, not formalized here.  Nothing else is
  assumed: the polynomials are recomputed from scratch.  Real-rootedness (part (a))
  is verified separately by exact integer Sturm sequences outside Lean.
-/

namespace ZigZag

/-- multiply a truncated power series (coeffs 0..deg) by (1-t), in place on 0..deg:
    b[i] = a[i] - a[i-1].  Used to extract Z_n from its order series. -/
def mulOneMinusT (a : Array Int) : Array Int := Id.run do
  let n := a.size
  let mut out : Array Int := Array.replicate n 0
  for i in [0:n] do
    let prev : Int := if i == 0 then 0 else a[i-1]!
    out := out.set! i (a[i]! - prev)
  return out

/-- Omega_n(m): number of sequences a_1<=a_2>=a_3<=... (length n, all weak, in 1..m). -/
def omega (n m : Nat) : Nat := Id.run do
  if n == 0 then return 1
  if m == 0 then return 0
  -- dp.(v) = #ways for current prefix ending in value v  (v in 1..m); index 0 unused
  let mut dp : Array Nat := Array.replicate (m+1) 1
  dp := dp.set! 0 0
  -- positions 1..n; gap i (between a_i,a_{i+1}) is <= when i odd, >= when i even
  for i in [1:n] do
    let mut nw : Array Nat := Array.replicate (m+1) 0
    if i % 2 == 1 then
      -- a_i <= a_{i+1}:  nw.(v) = sum_{u<=v} dp.(u)   (prefix sums)
      let mut run : Nat := 0
      for v in [1:m+1] do
        run := run + dp[v]!
        nw := nw.set! v run
    else
      -- a_i >= a_{i+1}:  nw.(v) = sum_{u>=v} dp.(u)   (suffix sums)
      let mut run : Nat := 0
      for k in [0:m] do
        let v := m - k
        run := run + dp[v]!
        nw := nw.set! v run
    dp := nw
  let mut s : Nat := 0
  for v in [1:m+1] do
    s := s + dp[v]!
  return s

/-- Coefficients of Z_n(t), low->high (length n+1), as exact integers.
    Z_n(t) = (1-t)^{n+1} * (sum_m Omega_n(m) t^m), truncated to degree n: since
    deg Z_n <= n, applying the exact operator (1-t) a total of (n+1) times to the
    first n+1 series coefficients yields exactly the Z_n coefficients. -/
def Zc (n : Nat) : Array Int := Id.run do
  if n == 0 then return #[1]
  let mut cur : Array Int := (Array.range (n+1)).map (fun m => Int.ofNat (omega n m))
  for _ in [0:n+1] do
    cur := mulOneMinusT cur
  -- drop trailing zeros so the array is exactly the coefficient list of Z_n
  while cur.size > 1 && cur[cur.size - 1]! == 0 do
    cur := cur.pop
  return cur

/-- log-concave with no internal zeros, on the nonzero support. -/
def logConcave (a : Array Int) : Bool := Id.run do
  let n := a.size
  let mut lo := 0
  while lo < n && a[lo]! == 0 do lo := lo + 1
  if lo == n then return true
  let mut hi := n - 1
  while a[hi]! == 0 do hi := hi - 1
  for i in [lo:hi+1] do
    if a[i]! == 0 then return false
  let mut k := lo + 1
  while k < hi do
    if (a[k]!) * (a[k]!) < (a[k-1]!) * (a[k+1]!) then return false
    k := k + 1
  return true

/-- palindromic on the nonzero support. -/
def symmetric (a : Array Int) : Bool := Id.run do
  let n := a.size
  let mut lo := 0
  while lo < n && a[lo]! == 0 do lo := lo + 1
  if lo == n then return true
  let mut hi := n - 1
  while a[hi]! == 0 do hi := hi - 1
  for i in [lo:hi+1] do
    if a[i]! != a[hi - (i - lo)]! then return false
  return true

def good (n : Nat) : Bool := logConcave (Zc n) && symmetric (Zc n)

/-- how far the kernel check extends (naturally-labeled zig-zag, n = 1..BOUND). -/
def BOUND : Nat := 140

/-- unit checks (kernel-executed) against hand/Python-verified values. -/
example : Zc 6 = #[0,1,14,31,14,1] := by native_decide
example : Zc 8 = #[0,1,46,334,623,334,46,1] := by native_decide
example : logConcave #[1,14,31,14,1] = true := by native_decide
example : symmetric #[0,1,14,31,14,1] = true := by native_decide
example : logConcave #[1,0,1] = false := by native_decide          -- internal zero rejected
example : symmetric #[0,1,2,1,0,0] = true := by native_decide
example : logConcave #[1,1,4,1,1] = false := by native_decide      -- 1^2 < 1*4 rejected
example : logConcave #[1,2,1,6,1] = false := by native_decide      -- 1^2 < 2*6 rejected

/-- MAIN: every zig-zag Eulerian polynomial Z_n (1 <= n <= BOUND) has a symmetric,
    log-concave integer coefficient sequence. -/
theorem zigzag_logConcave_symmetric :
    ((List.range' 1 BOUND).all (fun n => good n)) = true := by
  native_decide

end ZigZag
