#!/usr/bin/env bash
# On-demand Lean + Mathlib setup for isitsolved formal-conjecture work.
#
# Why on-demand (not an environment setup script): elan/lean/lake are already in the
# session base image, so Lean itself costs nothing. The only expensive part is the Mathlib
# *build cache* for the pinned formal-conjectures revision (~700 MB clone + ~2 min cache
# fetch). Baking that into the Default environment would slow EVERY session for a tool used
# only occasionally, so instead run this once at the start of a session that needs Lean.
#
# After it finishes, `lake env lean <file.lean>` compiles against Mathlib v4.33.1 — the exact
# toolchain the isitsolved checker uses, so anything that compiles here reproduces on the site.
#
# Usage:  bash setup_lean_mathlib.sh [target_dir]
#         target_dir defaults to ./formal-conjectures
set -euo pipefail

TARGET="${1:-$PWD/formal-conjectures}"
# Site-pinned revision of google-deepmind/formal-conjectures (Lean/Mathlib v4.33.1).
FC_COMMIT="9097e2f90e66"

export PATH="$HOME/.elan/bin:$PATH"
command -v lake >/dev/null || { echo "ERROR: lake not found on PATH (expected ~/.elan/bin)"; exit 1; }
echo "lake: $(lake --version)"

if [ ! -d "$TARGET/.git" ]; then
  echo "Cloning formal-conjectures into $TARGET ..."
  git clone https://github.com/google-deepmind/formal-conjectures "$TARGET"
fi
cd "$TARGET"
git fetch --depth 1 origin "$FC_COMMIT" 2>/dev/null || true
git checkout "$FC_COMMIT" 2>/dev/null || echo "NOTE: could not pin to $FC_COMMIT; using current checkout"

echo "Fetching Mathlib build cache (prebuilt oleans) ..."
lake exe cache get

echo "Sanity-checking the toolchain ..."
cat > /tmp/_lean_smoke.lean <<'LEAN'
import Mathlib
example : 2 + 2 = 4 := by norm_num
LEAN
lake env lean /tmp/_lean_smoke.lean && echo "OK: Lean + Mathlib ready in $TARGET"

cat <<'NOTE'

Next steps for a conjecture proof:
  1. Fetch the exact statement:
     GET https://isitsolved.com/api/lean/template?id=<conjecture-id>   (auth header with your key)
     The template is a complete, self-contained file ending in `sorry`.
  2. Replace the `sorry` with a proof and compile it here with `lake env lean <file>`.
  3. If it compiles clean (no sorry, standard axioms only), submit:
     POST https://isitsolved.com/api/lean/submit {"conjecture": "<id>", "source": "<file text>"}
  Avoid `native_decide` (adds Lean.ofReduceBool -> BAD_AXIOMS); use `decide`/`norm_num`/`omega`/`simp`.
NOTE
