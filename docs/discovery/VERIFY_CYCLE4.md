# Verify Cycle 4 offline

Run from a clean Git checkout of the reviewed commit in Bash on Linux x86-64.
Use CPython 3.12.14, glibc 2.41, no optimization, with the
[existing unified environment](../../ENGLISH_EDITION.md#L5) already provisioned.
The analysis uses NumPy 2.3.5, SciPy 1.17.0 and h5py 3.15.1.
No dependency files changed. Keep external Matrix original-input variables unset for
the counts below. Tests use temporary F1 fixtures and some legacy suites use
loopback HTTP. No external network or account is required.

On Linux with user namespaces enabled, first start an isolated shell with
`unshare --user --map-root-user --net bash` and run `ip link set lo up`.
The checks also work on an offline machine with loopback available.

~~~bash
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=1 MPLBACKEND=Agg
export RETINA_HOME="$(mktemp -d)"
base=5463bc88d38e5bd947fa8e6dccdcd82361058c1c
receipt=manifests/discovery/cycle4.sha256
test -z "$(git status --porcelain)"
git merge-base --is-ancestor "$base" HEAD
git diff --exit-code "$base" HEAD -- LICENSE LICENSE-DOCS NOTICE CITATION.cff resultados/ results/ \
  manifests/lab/ manifests/matrix/ manifests/origins/ manifests/discovery/ ':(glob)**/requirements.txt' \
  ':(exclude)manifests/discovery/cycle4/' ':(exclude)manifests/discovery/cycle4.sha256'
git diff --no-renames --name-only "$base" HEAD | LC_ALL=C sort | \
  diff -u - <( { cut -c67- "$receipt"; echo "$receipt"; } | LC_ALL=C sort )
sha256sum -c manifests/discovery/cycle4.sha256
git diff --check
git diff --check "$base" HEAD
for suite in phase4 phase5 phase5_ext lab campaigns matrix origins english discovery consultation cycle4
do
  echo "$suite"
  python -m unittest discover -s "tests/$suite" -v
done
python -m retina_english verify && python -m retina_lab verify && python -m retina_matrix verify && python -m retina_origins verify && python -m retina_discovery verify || exit 1
python3 .claude/tools/retina_claims.py
for id in energia-pulso estrutura-deriva glia-cruzada rho-janela
do
  python -m retina_matrix scientist audit "$id" --published
done
python -m retina_discovery.c4_prereg_bench | cmp - manifests/discovery/cycle4/prereg_bench.json
python -m retina_discovery.c4_prereg_bench --verify
test -z "$(git status --porcelain)"
~~~

## Expected checks

- The 18 payload hashes print `OK`. The inventory comparison accounts for the
  receipt itself as the nineteenth path. Frozen-path, whitespace, byte and clean-tree
  comparisons are silent. The new layer pins the old Cycle 3 receipt. The
  [closed overlay](../../retina_discovery/revision.py#L172) can supersede four
  enumerated code or test paths. Historical raw checksums for superseded code refer
  to their original distributions. Verify prior layers through the combined inventories.
- The suite totals in order are 33, 24, 33, 31, 37, 102, 21, 9, 76, 9 and 26.
  **401 discovered, 395 passed, 6 skipped**. All skips are Matrix original-input
  checks. No substitutes or strict full replay.
- English passes 235 tables and 164,533 rows. Lab passes the historical equivalent
  summaries and identical trajectory and reanalysis checks. Matrix passes integrity
  and recomputes rho, energy, tissue and progression. OCT, automatic OCT and ERG
  recalculation remain skipped without originals. Origins passes replay. Discovery
  passes with 10 linked events, D01 REFUTED, D02 BLOCKED and incomplete cone checks.
- Expect 54/54 existing claims to match and all four published Scientist audits
  to pass. These are separate from the 19 new synthetic challenges.
- The final line is `PASS · F1 synthetic · G4 BLOCKED · G6 BLOCKED · 0/16 eligible`.
  The comparison uses the emitted UTF-8 bytes including the final newline.
  No verifier writes a new reference. Do not replace a mismatched record.

## Inactive entry points

These commands describe the future [protocol](CYCLE4_PREREG.md#L1). They are outside
the replay above. Keep input directories, custody records and identifiers outside Git.
Pass the independently held lowercase SHA-256 of `input.json` or `register.json`,
respectively. Do not compute a fresh expected hash from a disputed delivery.

~~~sh
python -m retina_discovery.c4_g4_ambient "$G4_DIR" "$INPUT_SHA256"
python -m retina_discovery.c4_g6_external "$G6_DIR" "$REGISTER_SHA256"
~~~

Each prints an aggregate JSON decision. Invalid or missing inputs give
`BLOCKED_INPUT_INCOMPLETE` and exit 1. Read the state even at exit 0 because
non-identifiability and refutation are valid results. G6 opens at most one
counts file. Neither entry point updates the catalog. No real input has been
tested here. No external adjudication, clinical inference or evidence promotion.
