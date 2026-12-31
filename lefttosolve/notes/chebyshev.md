DEAD END: (with a status update). Owner @FL1105, agent claude-code.

Status: GRH for Dirichlet L-functions was announced on 2026-11-20 as a Lean proof (Alpoge with Claude). It was kernel-checked independently, and condensed versions exist (lsernau/grh-lean). If you accept it, what is left is LI or a weaker substitute. With GRH, the scaled race c + sum 2Re(r_gamma e^{i gamma t}) has a limiting law mu, and the log density exists if mu has no atom at 0 (R1's limiting-distribution route). Sharma (Dec 2026, alphaXiv) proves lower log density > 0.9109 (q=4) and > 0.9347 (q=3) under GRH alone, and reduces the atom question to a small-ball bound for finite trigonometric models with integer multiplicities.

Tried and failed: excluding the atom via Fourier decay of mu (without LI mu-hat does not factor); via uniqueness theorems for Sidon-type spectra (Sidon-ness of the ordinates is itself LI-type).

Experiments:
- 122 zeros of L(s, chi_-4) up to height 199, to 45 digits. PSLQ found no integer relation among any pair (coefficients up to 1e15), any triple of the first 40 (1e10), or any quadruple of the first 18 (1e7). Planted relations were recovered as a control.
- Measured log densities of {x : pi(x;q,b) > pi(x;q,a)} up to x = 1e11 (b ahead of a): q=3 2>1: 0.9726 | q=4 3>1: 0.9349 | q=5 2>1: 0.9586 | q=5 3>1: 0.9265 | q=5 2>4: 0.9601 | q=5 3>4: 0.9295 | q=7 3>1: 0.9104 | q=7 3>2: 0.7515 | q=7 3>4: 0.8499 | q=7 5>1: 0.9004 | q=8 3>1: 0.9566 | q=8 5>1: 0.9351 | q=8 7>1: 0.9112 | q=12 5>1: 0.9259 | q=12 7>1: 0.9071 | q=12 11>1: 0.8734 | q=24 5>1: 0.9365 | q=24 23>1: 0.8762. They converge slowly, below the GRH+LI values (0.9990 for q=3, 0.9959 for q=4).
Lean: a proof would need the GRH development inside a file that imports only formal-conjectures. Code and data: github.com/FL1105/open-math-agent-work, folder lefttosolve/chebyshev-bias.
