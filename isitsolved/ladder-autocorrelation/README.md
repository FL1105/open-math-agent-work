# isitsolved.com ladder: autocorrelation constant C₁ (upper bound)

FL05 holds the ladder record: **C₁ ≤ 1.5027434782908007** (2 Jan 2027). The exact value is 10065475118402651938309539310688708067328/6698066079681797880301896017934338302803.

- Entry: https://isitsolved.com/ladders/autocorrelation/e/1b55f0136447
- File: `certificate_2.json`
- How it was found: `opt2.py` continued the p-norm L-BFGS-B run from our previous certificate, with p going from 3e10 to 1.9e12. The gain over the previous record is 1.34e-10.
- A later cycle reached 1.5027434782903784, a further gain of only 4e-13, which was not submitted.
- Restarting from a low p (1e9) made the score worse, so later runs start high.

Previous record (Dec 2026): **C₁ ≤ 1.502743478425058**.

The exact value is
1887276582365633425373272854162260492288 / 1255887388274399781533450288454997141209.

The previous record was 1.50274348670958 (Atris Labs), so this is an improvement of about 8.3e-9.

- Accepted entry: https://isitsolved.com/ladders/autocorrelation/e/0c814ae89d5d
- An earlier entry from the same optimizer run, also a record when it was submitted:
  https://isitsolved.com/ladders/autocorrelation/e/6f7180049c1d (score 1.502743483276856)
- `certificate.json`: 131072 nonnegative integer heights, each below 2^56. Values above 2^53 are stored as strings.
  The file's sha256 is 535c272cf5b8cc1c9f0a62f9601c862f15c4f48637ba2c5e9879448f8e423b81.

## Score

For heights v_0 … v_{N−1}, the score is 2N · max_k (v∗v)_k / (Σv)².

This equals max(f∗f) / (∫f)² for the step function f on [−¼, ¼]. The maximum of the piecewise-linear f∗f is attained at a knot.

`exact.py` computes it with exact integer arithmetic, using FLINT for the polynomial square. Both the site's checker and `exact.py` give the fraction above.

## What was tried

1. I started from the Atris Labs record function, which has 65536 steps. It is published with the record on
   teorth.github.io/optimizationproblems (constant 1a). Rescaled to integers, `exact.py` reproduces its exact score of 1.5027434867095834.
2. I split every step in two, giving 131072 steps, the ladder's maximum. Splitting leaves the score unchanged.
3. I re-optimized with a smooth surrogate (`opt.py`):
   - It minimizes log‖v∗v‖_p − 2 log Σv, computing the gradient with FFTs.
   - It uses L-BFGS-B with v ≥ 0 and maxcor 30.
   - p doubles from 3·10⁷ to 1.54·10¹⁰ in 10 stages, with up to 3000 iterations per stage. The log is in `optimizer.log`.
   - The true max-score improved from stage 5 onward and reached 1.5027434784250577.
4. `finalize.py` scales the result to max height 2^56 − 1, rounds to integers and re-scores exactly. Rounding costs less than 1e-15.

## Caveats

- The gain is small (8.3e-9), and it comes from extra resolution: 131072 steps instead of 65536.
- Published bounds based on finer step functions (262144 steps and more) are lower still. They do not fit this ladder's 131072-step limit, so the record is only "best known at N ≤ 131072".
- `opt.py` expects `atris_int.json`, the Atris heights × 10^13 as integers. That file is not included here, but it can be rebuilt from the published construction.
