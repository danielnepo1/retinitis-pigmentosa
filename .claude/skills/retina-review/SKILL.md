---
name: retina-review
description: Runs the three internal reviewers of this repository on the current branch and merges their reports. Use before merging a branch, or when asked to review a change, a pull request or the state of the edition.
---

# Review of a change

The author of a change does not review it. Run the reviewers below as separate subagents and report what they return. Do not fix what they find in the same turn.

1. Find the base revision: the argument given, otherwise `git merge-base HEAD origin/main`, otherwise review the working tree as it is and say so.
2. Start `custody-auditor` and `claims-checker` together, each with the base revision.
3. When the change touches any `.md`, report, dashboard text or abstract, start `evidence-grade-reviewer` on the changed text.
4. When the change adds a study under `manifests/matrix/studies/`, ask `prereg-referee` for a retrospective reading of its pre-registration.
5. Merge the reports without softening them. Keep each reviewer's verdict and each list of what was not checked.

## Combined report

```
Base <sha> → HEAD <sha>

Custody:  REPRODUCES | DOES NOT REPRODUCE | UNDETERMINED IN THIS ENVIRONMENT
Numbers:  <n> match, <n> mismatch, <n> untraceable
Wording:  PASS | REVISE | BLOCK | not run

Blocking findings, with path:line.
Other findings.
Not checked, by reviewer.
```

The decision to merge belongs to the owner. State the findings and stop.
