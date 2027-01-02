"""C6-REVIEW/1. The review comments of pull request 24, each handled under a new identifier.

The frozen modules, plans and results of Cycle 5 are not edited: their bytes are pinned by the
inventories of that cycle. A defect in a frozen module is corrected here, in a function of this
package, with a test that shows the defect in the old function and its absence in the new one.
"""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import ast
import csv
import json
import os
import tempfile

from . import DATA, RESULTS, ROOT
from .util import write_csv, write_json

REGISTER = DATA / "review_pr24.json"
SEAL = DATA / "battery_seal_addendum.json"
MODELS = DATA / "cohort_eligibility_models.csv"
SEALED_FILES = ("battery.py", "controls.py", "methods.py", "permutation.py", "simulate.py", "states.py")


class Mismatch(Exception):
    """A replay that does not give the frozen bytes. Nothing was written to the frozen folder."""


def selection_loss(levels, shares, target):
    """Smallest share of cells that must be gone for selection alone to bring the mean down to `target`.

    Correction of retina_cycle5.controls.selection_loss (comment 5114912121): a state with a share of
    zero holds no cell, so it is left out before anything is divided by a share, and states with the
    same level are merged. For shares that are all above zero the answer is the one of the old function.
    """
    merged = {}
    for level, share in zip(levels, shares):
        merged[Fraction(level)] = merged.get(Fraction(level), Fraction(0)) + Fraction(share)
    if sum(merged.values()) != 1 or any(share < 0 for share in merged.values()):
        raise ValueError("shares must be non-negative and sum to one")
    present = sorted((level, share) for level, share in merged.items() if share > 0)
    absent, target = sorted(level for level, share in merged.items() if share == 0), Fraction(target)
    if sum(level * share for level, share in present) <= target:
        return dict(loss=Fraction(0), loss_by_level={level: Fraction(0) for level, _ in present}, states_without_cells=absent)
    if present[0][0] > target:
        return dict(loss=None, loss_by_level=None, states_without_cells=absent)
    kept, mass, total = {}, Fraction(0), Fraction(0)
    for level, share in present:
        if level <= target or total + share * level <= target * (mass + share):
            part = share
        else:
            part = max(Fraction(0), (target * mass - total) / (level - target))
        kept[level] = part
        mass, total = mass + part, total + part * level
    return dict(loss=1 - mass, loss_by_level={level: 1 - kept[level] / share for level, share in present},
                states_without_cells=absent)


def models_cell(text):
    """The models of one row of the frozen eligibility table, as a sorted list. The frozen cell is the text of a Python set."""
    text = text.strip()
    if text in ("", "set()"):
        return []
    if text.startswith("{") and text.endswith("}"):
        return sorted(str(v) for v in ast.literal_eval(text))
    return sorted(v for v in text.split(";") if v)


def eligibility_models():
    """Comment 5114912143: the models column, written again in a fixed order. The frozen table is not edited."""
    path = ROOT / "manifests/cycle5/COHORT_ELIGIBILITY.csv"
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    out = [dict(id=r["id"], models=";".join(models_cell(r["models"])), frozen_cell=r["models"], c5_class=r["c5_class"])
           for r in rows]
    write_csv(MODELS, out, ["id", "c5_class", "models", "frozen_cell"])
    return dict(rows=len(out), cells_written_as_a_set=sum(r["frozen_cell"].startswith(("{", "set(")) for r in out),
                cells_with_two_or_more_models=sum(";" in r["models"] for r in out),
                reading="A set with two or more members has no fixed order between runs of Python, so the frozen text of such a "
                        "cell can differ from a regenerated one. The class of a row does not depend on the order.")


def battery_seal(write=False):
    """Comment 5114912089: the digest of the battery module and of its rule tables, beside the five that the seal held."""
    from retina_cycle5 import battery
    package = ROOT / "retina_cycle5"
    inventory = {line.split()[-1]: line.split()[0] for line in (ROOT / "manifests/cycle5/cycle5.sha256").read_text().splitlines() if line.strip()}
    files = {name: sha256((package / name).read_bytes()).hexdigest() for name in SEALED_FILES}
    tables = dict(ideal=battery.IDEAL, scores=battery._SCORES, default=battery._DEFAULT, gates=battery._GATES,
                  predictions=[[key, text] for key, text, _ in battery.PREDICTIONS], margin=battery.MARGIN,
                  replicates=battery.REPLICATES, development=list(battery.DEVELOPMENT))
    found = dict(id="C6-SEAL/1", addendum_to="C5-STRESS/1", code_sha256=files,
                 rule_tables_sha256=sha256(json.dumps(tables, sort_keys=True, default=str).encode()).hexdigest(),
                 in_the_cycle5_inventory={name: inventory.get(f"retina_cycle5/{name}") == digest for name, digest in files.items()},
                 sealed_seed_run=False,
                 rule="A run on the sealed seed is valid only if the six files and the rule tables give these digests when it starts. "
                      "The seal written by retina_cycle5.battery.specification holds five files and not battery.py, which holds the "
                      "ideal readings, the scoring and the predictions.",
                 limit="The two development runs were sealed without battery.py. That cannot be repaired afterwards. What can be "
                       "shown is that the battery module of main gives their recorded rows again (C6-REFIT/1, part B).")
    if write:
        write_json(SEAL, found)
    return found


def check_battery_seal():
    stored, now = json.loads(SEAL.read_text(encoding="utf-8")), battery_seal()
    if stored["code_sha256"] != now["code_sha256"] or stored["rule_tables_sha256"] != now["rule_tables_sha256"]:
        raise Mismatch("the battery or its rule tables changed after the addendum was written")
    return True


def guarded_replay(module, names, run, strict=True):
    """Comments 5114912112 and 5114912178: replay a recorded module without letting it write over its frozen result.

    The module's output paths are pointed at a temporary folder while `run` executes. The new bytes are
    compared with the frozen ones. A difference raises Mismatch and the frozen files are untouched either way.
    """
    frozen = {name: Path(getattr(module, name)) for name in names}
    before = {name: path.read_bytes() for name, path in frozen.items()}
    with tempfile.TemporaryDirectory() as folder:
        try:
            for name, path in frozen.items():
                setattr(module, name, Path(folder) / path.name)
            run()
            new = {name: (Path(folder) / path.name).read_bytes() for name, path in frozen.items()}
        finally:
            for name, path in frozen.items():
                setattr(module, name, path)
    if any(path.read_bytes() != before[name] for name, path in frozen.items()):
        raise Mismatch("a frozen file changed during the replay")
    different = sorted(str(frozen[name].relative_to(ROOT)) for name in names if new[name] != before[name])
    if different and strict:
        raise Mismatch(f"the replay does not give the frozen bytes of {', '.join(different)}")
    return {str(path.relative_to(ROOT)): dict(frozen_sha256=sha256(before[name]).hexdigest(), same_bytes=new[name] == before[name],
                                              frozen_lines=before[name].count(b"\n"), replayed_lines=new[name].count(b"\n"))
            for name, path in frozen.items()}


def replay_artifact(folder, strict=True):
    from retina_cycle5 import artifact
    return guarded_replay(artifact, ("RESULT", "PAGE"), lambda: artifact.main(folder), strict)


def replay_within(matrix, strict=True):
    from retina_cycle5 import within_cone
    return guarded_replay(within_cone, ("RESULT", "PAGE"), lambda: within_cone.main(matrix), strict)


KNOWN_EXTENDED_PAGES = frozenset({"docs/cycle5/ARTIFACT.md"})


def replays(folder, matrix=None):
    """C6-REPLAY/1: what a replay of the two modules gives, recorded without writing over anything."""
    artifact_out = replay_artifact(folder, strict=False)
    unexpected_artifact = sorted(
        path for path, found in artifact_out.items()
        if not found["same_bytes"] and path not in KNOWN_EXTENDED_PAGES
    )
    if unexpected_artifact:
        raise Mismatch(f"the artifact replay does not match the frozen bytes of {', '.join(unexpected_artifact)}")
    if matrix:
        within_out = replay_within(matrix, strict=False)
        unexpected_within = sorted(
            path for path, found in within_out.items() if not found["same_bytes"]
        )
        if unexpected_within:
            raise Mismatch(f"the within-cone replay does not match the frozen bytes of {', '.join(unexpected_within)}")
    else:
        within_out = "NOT_RUN: the pinned matrix was not supplied"
    out = dict(
        id="C6-REPLAY/1",
        rule="A replay through retina_cycle6.review compares and refuses. It never writes into a frozen folder.",
        artifact=artifact_out,
        within_cone=within_out,
    )
    pages = [path for part in (out["artifact"], out["within_cone"]) if isinstance(part, dict)
             for path, found in part.items() if not found["same_bytes"]]
    out["files_that_a_plain_replay_would_have_changed"] = pages
    if matrix:
        out["reading"] = ("Both result files are reproduced byte for byte by the recorded code. "
                          "Only the known post-run extended page (docs/cycle5/ARTIFACT.md) differs: "
                          "the unguarded main() of the module would have replaced it with the shorter generated page.")
    else:
        out["reading"] = ("The artifact result file is reproduced byte for byte by the recorded code, and only the known "
                          "post-run extended page (docs/cycle5/ARTIFACT.md) differs. "
                          "The within-cone replay is NOT_RUN because the pinned matrix was not supplied.")
    write_json(RESULTS / "C6-REPLAY-1.json", out)
    return out


def depth_check(seeds=(11, 12)):
    """Comment 5114912153: the depth flag computed again without the outcome genes, on the development cohorts (F1)."""
    import math
    import numpy as np
    from retina_cycle5 import battery, methods, simulate as sim
    work = Path(os.environ.get("RETINA_C6_WORK") or tempfile.gettempdir()) / "C6-DEPTH.parts"
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for seed in seeds:
        if seed == battery.SEED:
            raise ValueError("the sealed seed is not run")
        recorded = json.loads((ROOT / f"manifests/cycle5/stress/development/seed_{seed}/results.json").read_text(encoding="utf-8"))
        for name, scenario in sim.SCENARIOS.items():
            for index in range(battery.REPLICATES):
                part = work / f"{seed}_{name}_{index}.json"
                if part.is_file():
                    rows += json.loads(part.read_text(encoding="utf-8"))
                    continue
                cohort, found = sim.generate(scenario, battery.stream(seed, name, index)), []
                for rule in battery.RULES:
                    depth = {"WT": [], "RP": []}
                    for sample in cohort:
                        v = methods.classify(sample, rule)
                        if v["called"].any():
                            depth[sample.arm].append((float(np.median(v["total"][v["called"]])), float(np.median(v["other"][v["called"]]))))
                    middle = lambda arm, k: float(np.median([d[k] for d in depth[arm]] or [1.0]))
                    flag = lambda k: abs(math.log2(middle("RP", k) / middle("WT", k))) > math.log2(1.5)
                    old = recorded["scenarios"][name]["replicates"][index][rule]
                    found.append(dict(seed=seed, scenario=name, replicate=index, family=rule,
                                      recorded_flag="DEPTH_ASYMMETRY" in old.get("flags", []), with_outcome_genes=flag(0),
                                      without_outcome_genes=flag(1), recorded_reading=old["reading"]))
                part.write_text(json.dumps(found), encoding="utf-8")
                rows += found
    changed = [r for r in rows if r["with_outcome_genes"] != r["without_outcome_genes"]]
    out = dict(id="C6-DEPTH/1", grade="F1", seeds=list(seeds), rows=len(rows),
               recomputed_flag_equals_recorded=sum(r["with_outcome_genes"] == r["recorded_flag"] for r in rows),
               flag_changes_without_outcome_genes=len(changed), changed=changed,
               reading="The flag compares the median depth of called cones between the arms. The recorded one counts the outcome "
                       "genes in the depth; this one leaves them out, so a fall of the outcome genes cannot raise the flag.")
    write_json(RESULTS / "C6-DEPTH-1.json", out)
    return out


def _result(name):
    path = RESULTS / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def register():
    """The eleven comments and the stale index lines: what was done, under which identifier, and what it changes."""
    refit_a, refit_b, influence = _result("C6-REFIT-1A.json"), _result("C6-REFIT-1B.json"), _result("C6-INFLUENCE-1.json")
    replay, depth = _result("C6-REPLAY-1.json"), _result("C6-DEPTH-1.json")
    both = influence["both_groups_paired"]["primary"]
    p_changed = sum(any((c["p_changes_under_refit"] or {}).values()) for c in refit_a["contrasts"])
    entries = [
        dict(comment=5114912073, where="retina_cycle5/artifact.py:308", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REFIT/1 part A",
             what="The control means, the gene states and the indices are computed again for every assignment (R1), and a "
                  "label-free reference is reported beside it (R2).",
             found=f"An exact p changes in {p_changed} of {len(refit_a['contrasts'])} readings. Verdicts under the refit: main "
                   f"{refit_a['summary']['main']['R1_refit']}, identity-only {refit_a['summary']['identity_only']['R1_refit']}. "
                   "With the refit a design of 3 against 3 can give 1/20, because the refitted statistic is not symmetric.",
             merged_verdict_changes=refit_a["any_verdict_changes_under_refit"], evidence="manifests/cycle6/results/C6-REFIT-1A.json"),
        dict(comment=5114912099, where="retina_cycle5/states.py:131", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REFIT/1 part B",
             what="The wild-type references and the bounds are fitted again for every assignment, on the development seeds 11 and 12 (F1).",
             found=None if refit_b is None else
             f"Status {refit_b['status']}: {refit_b['cohorts']} of 160 cohorts. Recorded rows reproduced exactly: "
             f"{refit_b['recorded_rows_reproduced_exactly']} of {refit_b['rows_compared']}. Of {refit_b['selection_bound_tests']} tests, "
             f"p changes in {refit_b['p_changes']} and the verdict of the test in {refit_b['test_verdict_changes']}. "
             f"Readings of the battery that change: {refit_b['reading_changes']}.",
             merged_verdict_changes=None if refit_b is None else bool(refit_b["reading_changes"]),
             evidence="manifests/cycle6/results/C6-REFIT-1B.json"),
        dict(comment=5114912089, where="retina_cycle5/battery.py:248", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-SEAL/1",
             what="An addendum pins battery.py and the digest of its rule tables beside the five files of the seal. A sealed run is "
                  "valid only if retina_cycle6.review.check_battery_seal passes when it starts.",
             found="The two development runs were sealed without battery.py and that cannot be repaired afterwards. The battery of "
                   "main gives their recorded rows again (part B above). The sealed seed was not run.",
             merged_verdict_changes=False, evidence="manifests/cycle6/battery_seal_addendum.json"),
        dict(comment=5114912112, where="retina_cycle5/artifact.py:583", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REPLAY/1",
             what="retina_cycle6.review.guarded_replay runs the module with its outputs in a temporary folder, compares the bytes and "
                  "raises on a difference. It never writes into a frozen folder.",
             found=None if replay is None else "result.json is reproduced byte for byte. " + (
                 "The frozen page docs/cycle5/ARTIFACT.md has {frozen_lines} lines and the generated one {replayed_lines}: a plain "
                 "replay would have replaced the page and dropped what was added after the run.".format(**replay["artifact"]["docs/cycle5/ARTIFACT.md"])
                 if not replay["artifact"]["docs/cycle5/ARTIFACT.md"]["same_bytes"] else "The page is reproduced as well."),
             merged_verdict_changes=False, evidence="manifests/cycle6/results/C6-REPLAY-1.json"),
        dict(comment=5114912178, where="retina_cycle5/within_cone.py:244", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REPLAY/1",
             what="The same guard, for the within-cone module.",
             found=None if replay is None or not isinstance(replay["within_cone"], dict) else
             "; ".join(f"{path}: {'same bytes' if found['same_bytes'] else 'differs'}" for path, found in replay["within_cone"].items()),
             merged_verdict_changes=False, evidence="manifests/cycle6/results/C6-REPLAY-1.json"),
        dict(comment=5114912167, where="retina_cycle5/sorted_cones.py:87", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-AUDIT/1",
             what="retina_cycle6.sorted_audit.describe gives LIBRARY_BELOW_MINIMUM and no level for a library with a total of zero. "
                  "A test shows the old function raising ZeroDivisionError on the same input.",
             found="No library of the recorded run is near zero, so no recorded value depends on it.",
             merged_verdict_changes=False, evidence="tests/cycle6/test_audit.py"),
        dict(comment=5114912198, where="manifests/cycle5/sorted/plan.json:815; docs/cycle5/SORTED_CONES.md:308", disposition="CLARIFIED",
             identifier="C6-INFLUENCE/1 (both_groups_paired)",
             what="The recorded pairing merges the retinas of one group at a time. Both groups merged at once were not checked.",
             found=f"Both groups merged into three supposed mice each: {both['pairings']} pairings, 20 assignments, smallest p "
                   f"{both['smallest_p']['exact']}. All {both['at_smallest_p']} pairings give p = 1/10 and none is below 1/20. "
                   "The sentence 'the pairing reading bounds this' holds for one group at a time only. If each mouse gave both "
                   "retinas in both groups, the registered rule would read INDETERMINATE (P_NOT_BELOW_ALPHA). The animal of each "
                   "retina is not reported, so this is not decided.",
             merged_verdict_changes=False, verdict_note="LOWER stays as recorded. Its dependence on the unit is now stated.",
             evidence="manifests/cycle6/results/C6-INFLUENCE-1.json"),
        dict(comment=5114912121, where="retina_cycle5/controls.py:116", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REVIEW/1",
             what="retina_cycle6.review.selection_loss leaves out states without cells and merges equal levels.",
             found="For levels [4, 1], shares [1, 0] and target 2 the old function raises ZeroDivisionError; the new one answers that "
                   "selection alone cannot reach the target. For shares above zero both agree.",
             merged_verdict_changes=False, evidence="tests/cycle6/test_review.py"),
        dict(comment=5114912143, where="retina_cycle5/eligibility.py:74", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-REVIEW/1",
             what="The models column is written again in a fixed order in manifests/cycle6/cohort_eligibility_models.csv. "
                  "The frozen table is not edited.",
             found="55 of 141 frozen cells hold the text of a Python set, 47 of them with two or more members, whose order is not "
                   "fixed between runs. The class of a row tests membership and does not depend on the order.",
             merged_verdict_changes=False, evidence="manifests/cycle6/cohort_eligibility_models.csv"),
        dict(comment=5114912153, where="retina_cycle5/methods.py:124", disposition="FIXED_UNDER_NEW_IDENTIFIER", identifier="C6-DEPTH/1",
             what="The depth flag is computed again from the depth without the outcome genes, on the development cohorts (F1).",
             found=None if depth is None else
             f"{depth['rows']} readings: the flag changes in {depth['flag_changes_without_outcome_genes']}.",
             merged_verdict_changes=None if depth is None else False, evidence="manifests/cycle6/results/C6-DEPTH-1.json"),
        dict(comment=5114912210, where="retina_cycle5/states.py:14", disposition="CLARIFIED", identifier="C6-REVIEW/1",
             what="The claim is restricted. A count of cone cell bodies made without RNA can refute selection by survival: the "
                  "account in which the low-Gnat2 cones are the ones left alive. It cannot refute selection at recovery or at "
                  "identification, where cells that are alive are lost in dissociation or are not called cones.",
             found="Those two routes need a measurement of capture by state, which no count of cell bodies gives.",
             merged_verdict_changes=False, evidence="docs/cycle6/REVIEW_PR24.md"),
        dict(comment=None, where="docs/cycle5/README.md:53-54", disposition="FIXED_IN_PLACE", identifier="owner's adjustment E",
             what="The two status lines of gates RC5-7 and RC5-8 now say that they are the interim close-out and what came after.",
             found="The approval of pull request 24 at d594c053 is the owner's statement. The audit record is not in the repository.",
             merged_verdict_changes=False, evidence="docs/cycle5/README.md"),
    ]
    out = dict(id="C6-REVIEW/1", source="copilot-pull-request-reviewer on pull request 24, read on 2027-01-01 after the merge",
               rule="Frozen plans, results and modules are not edited. Each correction lives in retina_cycle6 under its own identifier.",
               comments=11, handled=sum(e["comment"] is not None for e in entries),
               any_merged_verdict_changes=any(e["merged_verdict_changes"] is True for e in entries),
               pending=[e["identifier"] for e in entries if e["found"] is None], entries=entries)
    write_json(REGISTER, out)
    return out
