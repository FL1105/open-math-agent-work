/-
Formal receipt for IIS-O-5104 (perfect 2-error-correcting codes over arbitrary alphabets).

A perfect 2-error-correcting q-ary code of length n must satisfy TWO classical
necessary conditions:
  (1) sphere-packing (Hamming): V2(q,n) ∣ q^n, where
         V2 = 1 + n(q-1) + C(n,2)(q-1)^2   (the size of a Hamming ball of radius 2);
  (2) Lloyd's theorem: the Lloyd polynomial
         Ψ2(x) = (q-1)^2 C(n-x,2) - (q-1)(x-1)(n-x) + C(x-1,2)
       must have two DISTINCT INTEGER roots in {1,...,n}.
Both are decidable in integer arithmetic (Ψ2 is integer-valued at integer x).

Theorem (native_decide): for every alphabet size q with 2 ≤ q ≤ Q and every length
n with 5 ≤ n ≤ N, the only (q,n) satisfying BOTH necessary conditions are
(q,n) = (2,5) (binary repetition, trivial) and (q,n) = (3,11) (ternary Golay).
In particular NO non-prime-power alphabet admits a perfect 2-EC code in this range.
-/

def Q : Nat := 60
def N : Nat := 120

/-- Hamming ball volume of radius 2 (n*(n-1) is even, so the /2 is exact). -/
def V2 (q n : Nat) : Nat := 1 + n * (q - 1) + (n * (n - 1) / 2) * (q - 1) ^ 2

/-- sphere-packing divisibility V2 ∣ q^n. -/
def divOK (q n : Nat) : Bool := q ^ n % V2 q n == 0

/-- Lloyd polynomial Ψ2(x) in exact integers (consecutive-integer products are even). -/
def psi2 (q n x : Int) : Int :=
  (q - 1) ^ 2 * ((n - x) * (n - x - 1) / 2) - (q - 1) * (x - 1) * (n - x) + (x - 1) * (x - 2) / 2

/-- number of integer roots of Ψ2 in {1,...,n}. -/
def numRoots (q n : Nat) : Nat :=
  (List.range n).countP (fun i => psi2 (Int.ofNat q) (Int.ofNat n) (Int.ofNat i + 1) == 0)

/-- both necessary conditions hold. -/
def necessary (q n : Nat) : Bool := divOK q n && Nat.ble 2 (numRoots q n)

/-- for a pair in range, either a necessary condition fails or it is a known code. -/
def ok (q n : Nat) : Bool :=
  (!(Nat.ble 2 q && Nat.ble 5 n)) || (! necessary q n)
    || (q == 2 && n == 5) || (q == 3 && n == 11)

def check : Bool :=
  (List.range (Q + 1)).all (fun q => (List.range (N + 1)).all (fun n => ok q n))

/-- Sanity: the two genuine perfect 2-codes DO pass both necessary conditions. -/
example : necessary 2 5 = true := by native_decide
example : necessary 3 11 = true := by native_decide

/-- Main formal exclusion over the range [2,Q] × [5,N]. -/
theorem perfect2EC_range : check = true := by native_decide

#eval check
#eval (necessary 15 11, numRoots 15 11)  -- (15,11) passes divisibility but has only 1 integer root
#eval (divOK 15 11, numRoots 15 11)
