# Baseline before Cycle 6

Taken on unmodified main `e32ead1dfcc3a9ce2dbb59551c2a397111240dea` (merge of pull request 24), before any file of Cycle 6
existed, on 2027-01-01.

## Environment

| Item | Reference | This run |
|---|---|---|
| Python | CPython 3.12.14 | CPython 3.12.3 (3.12.14 could not be installed in this container) |
| Packages | `retina_matrix/requirements.txt`, `scripts/phase5/requirements.txt`, `retina_lab/requirements.txt`, installed together | the same three files; `scripts/requirements.txt` not used |
| Virtual environment and `RETINA_HOME` | outside the repository | outside the repository |
| `PYTHONDONTWRITEBYTECODE` | 1 | 1 |

The Python patch version is a deviation from the reference environment. Any difference below may come from it.

## Verifications

| Command | Exit |
|---|---|
| `python -m retina_english verify` | 0 |
| `python -m retina_lab verify` | 0 |
| `python -m retina_matrix verify` | 0 |
| `python -m retina_discovery verify` | 0 |
| `python .claude/tools/retina_claims.py` | 0 |
| phase 2 verification | 0 |
| `python -m retina_origins verify` | 1 |

## Test suites

| Suite | Tests | Result |
|---|---|---|
| campaigns | 37 | OK |
| consultation | 9 | OK |
| cycle4 | 26 | OK |
| cycle5 | 419 | OK, 3 skipped |
| discovery | 76 | OK |
| english | 9 | OK |
| lab | 31 | OK |
| matrix | 102 | OK, 6 skipped |
| observatory | 27 | OK |
| phase4 | 33 | OK |
| phase5 | 24 | OK |
| phase5_ext | 33 | OK |
| origins | 21 | 1 error |

## The one failure that predates Cycle 6

`python -m retina_origins verify` exits 1 and the `origins` suite has one error, `ValueError: Diverging Replay`, raised at
`retina_origins/__main__.py:55`. It occurs on main before any change of this cycle. Its cause was not investigated: it may be
the environment (the Python patch version, or a numeric library), or a defect. No reference was regenerated to make it pass,
and Cycle 6 does not touch `retina_origins`.

## Protection

`python -m retina_cycle6 verify` compares the protected folders (`manifests/cycle5`, `manifests/discovery`,
`manifests/matrix`, `results`, `archive`, `migration`, `data`, `retina_cycle5`, the negative-results registers) with
`origin/main` and checks the frozen sha256 inventories of Cycle 5. One file outside those folders was edited in place at the
owner's request: `docs/cycle5/README.md`, whose two gate lines RC5-7 and RC5-8 now carry a dated note.
