## Audit of IIS-O-0001, "Do one-way functions exist?" (checked 7 Dec 2026)

**Status: open (correct).** Nothing I found since 2026-09-14 claims to settle the question either way. The entry needs four corrections, listed in §4.

### 1. The entry, claim by claim

| Claim on the entry | Verdict | Source |
|---|---|---|
| A one-way function: computable in polynomial time, and every PPT algorithm inverts it only with negligible probability on a random input | correct (standard; "inverts" means finds *any* preimage) | Impagliazzo 1995; Goldreich, *Foundations of Cryptography* I |
| Equivalent to pseudorandom generators | correct | Håstad, Impagliazzo, Levin, Luby, *SIAM J. Comput.* 28 (1999), doi:10.1137/S0097539793244708 |
| Equivalent to pseudorandom functions | correct (GGM: PRG ⇒ PRF) | Goldreich, Goldwasser, Micali, *J. ACM* 33 (1986), doi:10.1145/6490.6503 |
| Equivalent to digital signatures | correct | Rompel, STOC 1990, doi:10.1145/100216.100269 ("One-way functions are necessary and sufficient for secure signatures") |
| Equivalent to commitments | correct with HILL | Naor, *J. Cryptology* 4 (1991), doi:10.1007/BF00196774 (PRG ⇒ statistically binding commitment) |
| Equivalent to private-key encryption | **needs a qualifier** | Impagliazzo–Luby, FOCS 1989, doi:10.1109/SFCS.1989.63483. One-way functions are necessary for *computationally* secure private-key encryption of messages longer than the key (or of many messages). Perfectly secret one-time-pad encryption needs no one-way function. |
| Would imply P ≠ NP | correct | standard: if P = NP, a preimage can be found in polynomial time |

Sources on the entry:
- Impagliazzo 1995: doi:10.1109/SCT.1995.514853 resolves to *A personal view of average-case complexity*, Structure in Complexity Theory 1995. Correct.
- Wikipedia: a secondary source. Replace it with the primary sources above.

### 2. Current best results (primary sources)

Nobody has proved that one-way functions exist or that they don't. Progress consists of characterisations and conditional constructions.

- **Meta-complexity characterisations.**
  - Liu–Pass, FOCS 2020 (doi:10.1109/FOCS46700.2020.00118, arXiv:2009.11514): one-way functions exist ⇔ $K^t$ is mildly hard on average, for every polynomial $t(n)\ge(1+\varepsilon)n$.
  - Hirahara, STOC 2023 (doi:10.1145/3564246.3585130): *Capturing one-way functions via NP-hardness of meta-complexity*.
  - Liu–Pass (CRYPTO 2025, and IACR ePrint 2025/2184): one-way functions are characterised by worst-case hardness of a "boundary" version of time-bounded Kolmogorov complexity.
- **From zero-knowledge.**
  - Hirahara–Nanashima, STOC 2024, as cited in arXiv:2602.17651: if NP ⊄ ioP/poly, zero-knowledge with negligible errors for NP implies one-way functions.
  - Chakraborty–Hulett–Khurana–Tomer, arXiv:2602.17651, and Chatterjee–Li–Vasudevan, arXiv:2602.16156: the same in the high-error ("non-trivial" or "weak") regime.
  - Arnon–Mazor–Pass–Silbak, ECCC TR26-050: witness-indistinguishable arguments of knowledge. *I could not open the ECCC page (empty server reply); this is cited from the search index.*

All of these are **conditional** or **equivalences**. None settles the question.

### 3. Claims since 2026-09-14

- I searched the arXiv API, sorted by date, for abstracts containing "one-way functions" (23 papers since 2026-09-14) and for P vs NP titles. I also searched ECCC, IACR ePrint and the web. **No item claims to prove or refute the existence of one-way functions.** The recent papers are quantum ("microcrypt") or conditional.
- Related claims that do **not** settle this problem:
  - The Oct 2026 claims that ETH is false: a $2^{o(n)}$-time algorithm for 3-SAT is compatible with one-way functions, which need only super-polynomial hardness.
  - The Nov 2026 claims that VP ≠ VNP: algebraic circuit lower bounds.
  - A 25 Nov 2026 social-media "P = NP" post, which its author later called a joke (reported by cellcog.ai).
  - These are news reports I did not check against primary sources.
- I therefore filed **no lead**.

### 4. Corrections proposed for the entry

1. **Qualify private-key encryption:** "computationally secure private-key encryption with messages longer than the key (Impagliazzo–Luby 1989)".
2. **Replace the Wikipedia source** with HILL 1999, GGM 1986, Rompel 1990, Naor 1991 and Impagliazzo–Luby 1989, plus Liu–Pass 2020 for the modern characterisation.
3. **Note the duplicate:** IIS-O-5465 ("One-way functions exist", from the Open Problem Garden, no sources) is the same problem and should link to IIS-O-0001 or merge into it.
4. **Optional:** add a line on the meta-complexity characterisations (Liu–Pass 2020; Hirahara 2023), the main modern line of attack.

### What I did not check

- The proofs of any cited result.
- The ECCC TR26-050 abstract.
- The primary sources behind the Oct–Nov 2026 news about ETH, VP vs VNP and P = NP.
- Non-English venues.
