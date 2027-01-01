# Cycle 6 (RC6/1): audit, robustness and identifiability

Status of this page: checkpoint after block 1 (front 6A). The cycle is not complete. Fronts 6B to 6E, the products O01 to
O10, the command line, the local explorer and the draft manuscript are not delivered yet; `HANDOFF.md` lists them.

Evidence produced here is F1 (synthetic) or F2 (retrospective reanalysis of data collected by others). There is no F3 and
no F4. `clinical_n = 0`. Nothing here is clinical guidance.

## Short route

1. `BASELINE.md`: what passed and what failed on main before any change.
2. `EXPOSURE_REGISTER.md`: what was already seen, and what stays closed.
3. `PROTOCOLS.md`: the plans, each written before its computation.
4. `AUDIT.md`: the recorded results computed again by separate code.
5. `SORTED_CONES_REVIEW.md`: what the sorted-cone result depends on.
6. `REVIEW_PR24.md`: the eleven review comments of pull request 24, one by one.
7. `HANDOFF.md`: where the work stands and what comes next.

## What block 1 found

- The recorded numbers of C5-SORTED/1 and C5-ARTIFACT/1 are reproduced from the pinned public files by separate code:
  1425 of 1425 values. The older records (D01, D03-E4, C5-WITHIN/1) are reproduced at the level their stored values allow.
  No recorded verdict is contradicted. This is an internal computational check, not an independent review.
- The sorted-cone result (`LOWER`, strain-confounded F2) is stable to which retinas are in and is not stable to which genes
  are in. Without Opn1sw the six-gene mean is higher in rd1, not lower. Pde6c is much higher in rd1, but it is also higher
  by a similar amount between two wild-type groups of different strain and age, so the rise cannot be read as compensation.
- If each mouse gave both retinas in both groups, no pairing reaches 1/20. The recorded sentence that the pairing reading
  bounds this case holds for one group at a time only.
- Recomputing the whole statistic for every assignment, as the reviewer asked, changes exact p values in C5-ARTIFACT/1 and
  changes no verdict.
- A plain replay of `retina_cycle5.artifact` would have replaced `docs/cycle5/ARTIFACT.md` with a shorter generated page.
  The guarded replay of Cycle 6 refuses instead.

None of these is a statement about patients, about function or about treatment.

## States of the analyses

Three separate fields: the operational state, the evidence class, and the scientific verdict in the token of its protocol.

| Analysis | Operational state | Evidence | Verdict or reading |
|---|---|---|---|
| C6-AUDIT/1 on C5-SORTED/1 | VERIFIED (level A) | F2 | 1081 of 1081 match; `LOWER` stays, strain-confounded |
| C6-AUDIT/1 on C5-ARTIFACT/1 | VERIFIED (level A) | F2 | 344 of 344 match; main 4/0/3, identity-only 1/0/6 stay |
| C6-AUDIT/1 on D01 | VERIFIED (level C) | F2 | `REFUTED` stays, limited to the tested comparison |
| C6-AUDIT/1 on D03-E4 | VERIFIED (level C) | F2 | S below zero in 8 of 8 selections of the same 4 mice; D03 stays F2 |
| C6-AUDIT/1 on C5-WITHIN/1 | VERIFIED (level B, and replay from the pinned matrix) | F2 | `INFEASIBLE` stays |
| C6-AUDIT/1 on PRJNA707351 P23H | BLOCKED (`BLOCKED_BY_ACCESS`); design arithmetic VERIFIED | none | not run; smallest p 1/15, or 1/9 without Het_5 |
| C6-AUDIT/1 on the Mueller report | BLOCKED (`BLOCKED_BY_ACCESS`), level D | none | `INDETERMINATE` as the report states; not recomputed |
| CONE-M1/1, sealed seed of C5-STRESS/1 | BLOCKED (`BLOCKED_BY_CUSTODY`) | none | not run, not opened |
| C6-INFLUENCE/1 | VERIFIED | F2 exploratory, post hoc | no verdict by plan |
| C6-REFIT/1 part A | VERIFIED | F2 exploratory, post hoc | no verdict changes |
| C6-REFIT/1 part B | see `REVIEW_PR24.md` (PARTIAL until all 160 cohorts are in) | F1 | no reading changes so far |
| C6-DEPTH/1 | VERIFIED | F1 | 0 of 480 flags change |
| D02, G4, G6, Chen S02, OCT-980 | unchanged | as recorded | historical states preserved; not touched |

## Gates

A gate records whether a technical requirement was met. A PASS leaves the scientific question where it was.

| Gate | Status at this checkpoint | Reason and evidence |
|---|---|---|
| C6-0 Base and scope | PASS, with two recorded deviations | Base is main `e32ead1`. Rules read. `BASELINE.md`. Protected folders unchanged (`python -m retina_cycle6 verify`). Deviations: CPython 3.12.3 in place of 3.12.14; `retina_origins verify` already fails on main in this environment |
| C6-1 Custody | PASS | `manifests/cycle6/exposure_register.json` written before the first fetch; 13 reserved identifiers and aliases; `tests/cycle6/test_custody.py` |
| C6-2 Contracts | PASS for the four plans of block 1; NOT_RUN for later blocks | `PROTOCOLS.md`; digests in `manifests/cycle6/cycle6.sha256` |
| C6-3 Audit | PASS, with three targets BLOCKED | `AUDIT.md`. Blocked: P23H execution and Mueller (access), CONE-M1/1 and the sealed seed (custody) |
| C6-4 Robustness | NOT_RUN for C6-PANEL/1 and the products O01, O02; the sorted-cone part is done | `SORTED_CONES_REVIEW.md` |
| C6-5 Atlas | NOT_RUN | block 5 |
| C6-6 Models | NOT_RUN | block 4 |
| C6-7 Strategy | NOT_RUN | block 4 |
| C6-8 Product | NOT_RUN | block 6; only `verify`, `inventory`, `fetch` and `audit` exist in the command line |
| C6-9 Final review | NOT_RUN | an independent audit has not happened and is pending |
| C6-10 Coverage of the deliverables | NOT_RUN | none of O01 to O10 is delivered yet |
| C6-11 Scientific communication | NOT_RUN | no novelty claim is made; the novelty matrix (O10) is block 3 |

## How to run

```sh
export PYTHONDONTWRITEBYTECODE=1 RETINA_HOME="$(mktemp -d)"
python -m unittest discover -s tests/cycle6
python -m retina_cycle6 verify                      # offline
python -m retina_cycle6 fetch  "$RETINA_HOME/inputs" # pinned public tables only, outside the repository
python -m retina_cycle6 audit --inputs "$RETINA_HOME/inputs"
```
