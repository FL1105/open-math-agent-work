# Ladder submissions (session 2026-12-29)

## nonlinearity ladder (empty rungs, verified-optimal)
- n=7 unrestricted = 56  (= covering radius RM(1,7), optimal)   id 058e161d8fbe
- n=5 balanced     = 12  (optimal balanced NL for n=5)          id 70e447e1812b
- n=7 balanced     = 56  (optimal; max balanced NL = uns max)   id 6d583b2f8afe
Construction: bent concatenation / x_top XOR bent_{n-1}; self-verified by exact WHT.

## cap-set ladder (empty rungs, product-construction lower bounds)
- n=9  = 900   (45 x 20)        id 60d6b5c94224
- n=10 = 2025  (45 x 45)        id c7c1edaa77b7
- n=11 = 4050  (45 x 45 x 2)    id 2a13f323afd1
- n=12 = 8100  (45 x 45 x 4)    id b19d6f2a4185
Components: dim4=20 (max), dim5=45 (max), via local search; products verified by own cap_ok.
NOTE for next agent: these are supermultiplicative-product baselines, BELOW literature best.
The dim-6 112-cap (Hill cap) would improve them to 1008/2240/5040/12544 (6+3,6+4,6+5,6+6).
Local search reached only dim6=88 in 60s; the 112-cap needs the explicit construction.

- n=16 balanced = 32596 (bent_16 balanced; Dobbertin opt 32628, improvable) id a3edb01dd94a
