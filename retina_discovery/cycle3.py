"""Verify the local, aggregate-only follow-ups without accessing external data."""
from math import isclose

from retina_matrix.validation import check
from . import DATA, DOCS, read
from . import c3_bench, c3_regional, c3_scout


def verify_reference(regional, score):
    check(regional["animal_n"] is None and regional["genes"] == list(c3_regional.IDS)[:3]
          and regional["protocol_sha256"] == c3_regional.sha(DOCS/"cycle3/REGIONAL_PROTOCOL.md"),
          "Regional design changed")
    a, b = [regional["regions"][k]["means"] for k in c3_regional.REGIONS]
    bounds = c3_regional.extrema(a, b)
    scale = regional["scale_only"]
    check(regional["extrema"] == bounds and all(
        abs(regional["grid"][k] - bounds[k]) < 1e-9 for k in ("min", "max", "span"))
        and scale["reference_sha256"] == c3_regional.sha(DATA/"selectivity.json")
        and scale["cone_S"] == score and scale["fraction"] == bounds["span"]/abs(score),
        "Regional estimate or reference changed")


def verify_calls(calls, discordance):
    for record in (calls, discordance):
        check(record["correction"] == "BLOCKED" and 0 <= record["replay_max_error"] <= 1e-12,
              "Unverified D03 replay")
        for row in record["variants"].values():
            for kind in ("rod", "cone"):
                r = row[kind]
                if r["status"] != "available":
                    check(r["delta"] is None and r["S"] is None and r["genes"] is None,
                          "Unavailable class has an estimate")
                    continue
                check(r["covered"] == {"WT": 2, "rd10": 2}, "Incomplete coverage")
                genes = r["genes"]
                panel = sum(genes.values()) / 3
                gnat = genes["Gnat1" if kind == "rod" else "Gnat2"]
                check(isclose(r["delta"], panel, abs_tol=1e-12, rel_tol=0)
                      and isclose(r["S"], 1.5*(gnat-panel), abs_tol=1e-12, rel_tol=0),
                      "Incompatible D03 class estimate")
            x, y = row["rod"]["delta"], row["cone"]["delta"]
            check(row["rod_minus_cone"] == (None if None in (x, y) else x-y), "Incompatible class difference")
    for arm, groups in discordance["primary_among_alternate_cones"].items():
        check(sum(groups.values()) == calls["variants"]["alternate"]["flow"][arm]["cone"]
              and groups["cone"] == calls["variants"]["agreement"]["flow"][arm]["cone"],
              "Alternate calls do not reconcile")


def review(public, questions):
    results = {k: read("cycle3/" + k) for k in
               ("cohorts", "regional", "bench", "singlecell", "discordance", "subsets", "hypotheses")}
    for item in results.values():
        check(item["eligible"] is False and item["clinical_n"] == 0, "Unapproved evidence claim")
    c3_scout.verify(results["cohorts"])
    verify_reference(results["regional"], public["selectivity"]["scores"]["primary"]["cone"])
    verify_calls(results["singlecell"], results["discordance"])
    subsets = results["subsets"]
    check(subsets["protocol_sha256"] == c3_regional.sha(DATA/"cycle3/subsets_protocol.json")
          and subsets["parent_sha256"] == c3_regional.sha(DATA/"cycle3/singlecell.json")
          and subsets["fixed_rod_delta"] == results["singlecell"]["variants"]["alternate"]["rod"]["delta"]
          and subsets["max_arithmetic_difference"] <= 1e-12, "Subset provenance mismatch")
    for row in subsets["rows"]:
        check(row["rod_minus_cone"] == subsets["fixed_rod_delta"] - row["cone"]["delta"]
              and row["cone"]["covered"] == {"WT": 2, "rd10": 2}, "Invalid subset contrast")
        for arm, counts in results["discordance"]["primary_among_alternate_cones"].items():
            check(row["cone"]["retained"][arm] == counts["cone"] + sum(counts[k] for k in row["added"]),
                  "Subset capture mismatch")
    check(results["bench"] == c3_bench.run(), "F1 grid mismatch")
    papers = {x["pmid"] for x in read("cycle3/papers")["records"]}
    for item in results["hypotheses"]["rows"]:
        check(item["qid"] in questions and len(item["path"]) == 3 and item["pmids"]
              and set(item["pmids"]) <= papers, "Missing Origins or source link")
    return results
