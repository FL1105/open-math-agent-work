/-
Formal certificate for IIS-O-1452 (growth constant of maximal cap sets in F_3^n).
A native_decide check that the listed 45 vectors form a cap in F_3^5
(no three distinct x,y,z with x+y+z = 0 mod 3) with no repeats.
A cap of size 45 in F_3^5 certifies the lower bound  lambda(cap) >= 45^(1/5) ~ 2.1411
for the cap-set growth constant (via supermultiplicativity of cap sizes).
-/

def vs : List (List Nat) := [
  [0, 2, 0, 0, 0],
  [0, 2, 1, 0, 0],
  [0, 0, 2, 0, 0],
  [1, 0, 2, 0, 0],
  [2, 0, 1, 1, 0],
  [2, 1, 1, 1, 0],
  [1, 2, 1, 1, 0],
  [2, 2, 2, 1, 0],
  [2, 2, 0, 2, 0],
  [0, 0, 1, 2, 0],
  [2, 0, 1, 2, 0],
  [0, 1, 1, 2, 0],
  [2, 1, 1, 2, 0],
  [0, 0, 2, 2, 0],
  [1, 2, 2, 2, 0],
  [1, 0, 0, 0, 1],
  [0, 1, 1, 0, 1],
  [1, 1, 1, 0, 1],
  [0, 2, 1, 0, 1],
  [2, 2, 1, 0, 1],
  [0, 0, 2, 0, 1],
  [0, 2, 2, 0, 1],
  [1, 2, 0, 1, 1],
  [1, 2, 1, 1, 1],
  [0, 1, 2, 1, 1],
  [2, 1, 2, 1, 1],
  [0, 0, 1, 2, 1],
  [1, 1, 1, 2, 1],
  [1, 2, 1, 2, 1],
  [2, 1, 2, 2, 1],
  [1, 0, 0, 0, 2],
  [2, 0, 0, 0, 2],
  [1, 1, 1, 0, 2],
  [2, 2, 1, 0, 2],
  [1, 0, 2, 0, 2],
  [1, 1, 2, 0, 2],
  [2, 2, 2, 0, 2],
  [1, 1, 2, 1, 2],
  [2, 0, 0, 2, 2],
  [0, 1, 0, 2, 2],
  [0, 2, 0, 2, 2],
  [1, 0, 2, 2, 2],
  [2, 0, 2, 2, 2],
  [0, 1, 2, 2, 2],
  [2, 1, 2, 2, 2]
]

def neg3 (x y : List Nat) : List Nat := List.zipWith (fun a b => (3 - (a + b) % 3) % 3) x y

/-- no collinear triple: for distinct x,y in vs, the third point -(x+y) is absent. -/
def capOK : Bool :=
  vs.all (fun x => vs.all (fun y =>
    if x == y then true
    else let z := neg3 x y; ! (vs.contains z && z != x && z != y)))

/-- no repeated vectors. -/
def noDup : Bool := vs.all (fun x => (vs.filter (fun y => y == x)).length == 1)

theorem capset_F3_5_size45 : capOK = true ∧ noDup = true ∧ vs.length = 45 := by
  native_decide

#eval (capOK, noDup, vs.length)
