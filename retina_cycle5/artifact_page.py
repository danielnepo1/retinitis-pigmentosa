"""C5-ARTIFACT/1 · the page after the run.

The plan, the analysis and the verdict rule are in retina_cycle5.artifact. They were committed before any outcome
was read and this module changes none of them. It adds two parts to the page that the analysis writes:

- an overview that is counted from the result, and
- the notes written after the run (manifests/cycle5/artifact/notes.json): deviations, observations on the inputs,
  a reading in plain words, the novelty searches and what was not checked.

    python3 -m retina_cycle5.artifact_page
"""

import json

from . import artifact

NOTES = artifact.RESULT.parent / "notes.json"
MARK = "## What each verdict means"


def cell(value):
    """A number as the analysis page writes it, without a minus sign on a value that rounds to zero."""
    return artifact._cell(round(value, 3) + 0.0)


def overview(result):
    """A few lines that count what the result holds. Nothing here is written by hand."""
    runs = [(d["id"], one) for d in result["datasets"] if d["status"] == "RUN" for one in d["contrasts"]]

    def named(items, more=lambda one: ""):
        return "; ".join(f"{name}, {one['name']}{more(one)}" for name, one in items) or "none"

    down = [(n, one) for n, one in runs if one["basis"] not in ("not_down", "infeasible")]
    flat = [(n, one) for n, one in runs if one["basis"] == "not_down"]
    none = [(n, one) for n, one in runs if one["basis"] == "infeasible"]
    other = [(n, one) for n, one in runs if one["sensitivity"]["identity_markers"]["verdict"] != one["verdict"]]
    loose = [(n, one) for n, one in runs if not one["sensitivity"]["stable"]]
    apart = [(n, one) for n, one in runs if one["nnls"]["agrees"] is False]
    lines = [
        "## Overview", "", "Counted from the result.", "",
        f"- Down and separated before adjustment ({len(down)} of {len(runs)} contrasts): {named(down)}.",
        f"- Not down ({len(flat)}): " + named(flat, lambda one: f" (Δ P {cell(one['delta']['P'])})") + ".",
        f"- Not feasible ({len(none)}): {named(none)}.",
        "- The identity-only markers give another verdict than the main reading in: "
        + named(other, lambda one: " ({verdict}, {basis})".format(**one["sensitivity"]["identity_markers"])) + ".",
        f"- Not stable when one marker is left out: {named(loose)}.",
        f"- The NNLS residual differs from A in sign or in separation in: {named(apart)}.",
    ]
    for name, one in down:
        markers = [f"{gene} {cell(row['log2_ratio'])}" for gene, row in one["per_gene"].items()
                   if row["set"] == "cone_markers" and row["state"] == "used"]
        lines.append(f"- Cone markers, log2 model over control, in {name}, {one['name']}: {', '.join(markers)}.")
    return lines + [""]


def after_the_run(notes):
    """What was written after the values were read. It is shown apart from the result and is no part of the plan."""
    found = notes["novelty"]
    lines = ["## After the run", "",
             "Written after the values were read. Nothing in this section is part of the pre-registration.", "",
             "Deviations from the plan: none." if not notes["deviations"] else "Deviations from the plan:"]
    lines += [f"- {text}" for text in notes["deviations"]]
    for note in notes["after_the_run"]:
        lines += ["", f"**{note['about']}.** {note['text']}"]
    lines += ["", "What the result says and what it does not say:", ""] + [f"- {text}" for text in notes["reading"]]
    lines += ["", "## Novelty", ""] + [f"- **{one['label']}**: {one['claim']}" for one in found["labels"]]
    lines += ["", found["why"], "", "The searches, as run:", ""]
    lines += [f"- `{one['query']}`: {one['matched']} matched, {one['returned']} returned" for one in found["searches"]]
    lines += ["", found["records"], ""]
    lines += [f"- {one['citation']} (PMID {one['pmid']}, [doi:{one['doi']}](https://doi.org/{one['doi']})): {one['says']}"
              for one in found["closest"]]
    return lines + ["", "## Not checked", ""] + [f"- {text}" for text in notes["not_checked"]] + [""]


def markdown(spec, result, notes=None):
    """The analysis page with the overview and, when there are notes, the section written after the run."""
    start, mark, rest = artifact.markdown(spec, result).partition(MARK)
    if not mark:
        raise ValueError(f"the analysis page has no section {MARK!r}")
    added = overview(result) + (after_the_run(notes) if notes else [])
    return start + "\n".join(added) + "\n" + mark + rest


def render():
    """Write the page from the result in the repository and from the notes, when they exist."""
    notes = json.loads(NOTES.read_text(encoding="utf-8")) if NOTES.exists() else None
    result = json.loads(artifact.RESULT.read_text(encoding="utf-8"))
    artifact.PAGE.write_text(markdown(artifact.plan(), result, notes), encoding="utf-8")


if __name__ == "__main__":
    render()
