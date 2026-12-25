"""Sensibilidade descritiva em energia com cinco sementes e três políticas."""

import argparse
import json
from pathlib import Path
from statistics import fmean
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def evaluate():
    from retina_campaigns.research import compare
    from retina_campaigns.store import Store
    from retina_campaigns.worker import loop

    scores = []
    policies = ["fixed", "adaptive", "random"]
    with TemporaryDirectory() as tmp:
        s = Store(tmp)
        for seed in [11, 17, 23, 31, 42]:
            plans = [dict(mission="B", policy=p, seed=seed, limit=35) for p in policies]
            ids = [s.create(plan) for plan in plans]
            loop(s, once=True)
            runs = [s.get(uid) for uid in ids]
            if any(run["state"] != "done" for run in runs):
                raise RuntimeError([d["reason"] for d in runs])
            for run, metrics in zip(runs, compare(runs), strict=True):
                metrics.pop("id")
                scores.append(
                    dict(
                        **metrics,
                        seed=seed,
                        checksum=run["checksum"],
                        levels=[
                            t["design"]["index"]
                            for t in run["trials"]
                            if t["design"]["mechanism"] == "M0"
                        ],
                    )
                )
    if any(r["matched"] != 5 or r["designs"] != 35 for r in scores):
        raise ValueError("Comparação incompleta.")
    averages = {p: fmean(r["linear_mae"] for r in scores if r["policy"] == p) for p in policies}
    return dict(environment=runs[0]["identity"]["environment"], mean_mae=averages, scores=scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--print-json", action="store_true")
    args = parser.parse_args()
    bench = evaluate()
    if args.print_json:
        print(json.dumps(bench, ensure_ascii=False, indent=2, allow_nan=False))
    elif bench != json.loads((ROOT / "manifests/campaigns/benchmark.json").read_bytes()):
        raise ValueError("Referências de energia divergentes.")
    else:
        print("PASS · 15 campanhas B · 525 simulações")
