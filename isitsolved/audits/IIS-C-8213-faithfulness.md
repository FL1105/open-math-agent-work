# Faithfulness reading: IIS-C-8213 (Heilbronn triangle, saving just below 1/68)

Filed as iis:2701.02153 (https://isitsolved.com/journal/ee9bbe0f244e) and linked to the claim (`addresses`).

**Verdict: faithful, with named gaps.**
- **Statement:** `Race.bound` at skudo492/heilbronn-prime-squares@ad189a98 proves the verifier's trusted `Bound (10^12/(68·10^12+1))` with no hypotheses. The statement copy is byte-identical to the verifier's file.
- **Definitions:** they match OpenAI's preprint definition of Δ(n) and the quantifiers of its Theorem 1.1.
- **No assumed estimates:** the estimates PROOF.md attributes to Alswek are proved in Part01–22.
- **No escape hatches:** no sorry, native_decide or axiom.
- **Arithmetic:** the exponent arithmetic in PROOF.md checks out exactly.
- **Gaps:**
  - I did not rebuild the project, so the verifier's run stands.
  - I did not compare Part01–22 with Alswek's source file.
  - I did not read the counting estimates line by line.
