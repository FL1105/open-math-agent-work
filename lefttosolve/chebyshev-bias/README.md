# Chebyshev's bias, general modulus: experiments and notebook

Target: `ChebyshevBias.rubinstein_sarnak_unconditional_chebyshev_bias.variants.general_modulus` on lefttosolve.com. **Not solved here**; the statement is open.

- `race.c`: sieve to N, measure the logarithmic density of {x : π(x;q,b) > π(x;q,a)} at each power of 10. Output in `results/q*.txt`.
- `curve.c`: min/max of the scaled race per bin, for the chart (`curve_q4.txt`).
- `zeros.py`, `pslq.py`: zeros of L(s, χ₋₄) to 45 digits (`zeros_chi4.json`) and an integer-relation search among them.
- `entries.json`: the notebook's text; `site/`: the static page (`site/build.py`, then `site/publish.sh`).
