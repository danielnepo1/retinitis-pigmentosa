"""Reproduzir um painel de seis campanhas em armazenamento limpo."""

import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def benchmark(store):
    from retina_campaigns.research import compare
    from retina_campaigns.worker import loop

    if store.listing():
        raise ValueError("Use um diretório novo.")
    plans = [(k, "adaptive") for k in "ACD"] + [("B", p) for p in ("random", "fixed", "adaptive")]
    ids = [store.create(dict(mission=k, policy=p)) for k, p in plans]
    loop(store, once=True)
    records = [store.get(uid) for uid in ids]
    for d in records:
        if d["state"] != "done":
            raise RuntimeError(d["reason"])
    return dict(
        version=records[0]["identity"]["version"],
        environment=records[0]["identity"]["environment"],
        campaigns=[
            dict(
                plan=d["plan"],
                seal=d["seal"],
                checksum=d["checksum"],
                count=d["count"],
                reason=d["reason"],
                metrics=d["report"]["metrics"],
                proposals=d["report"]["candidate_counts"],
                summary=d["report"]["synthetic"],
                levels=[
                    t["design"]["index"]
                    for t in d["trials"]
                    if t["design"]["mechanism"] in ("linear", "M0")
                ],
            )
            for d in records
        ],
        energy_comparison=[{k: v for k, v in row.items() if k != "id"} for row in compare(records[3:])],
    )


if __name__ == "__main__":
    from retina_campaigns.store import Store

    parser = argparse.ArgumentParser()
    parser.add_argument("--populate", type=Path, help="Guardar as campanhas em uma pasta nova")
    parser.add_argument("--print-json", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        result = benchmark(Store(args.populate or tmp))
    if args.print_json:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        saved = json.loads((ROOT / "manifests/campaigns/reference.json").read_bytes())
        if saved != result:
            raise ValueError("Divergência no ambiente, hashes ou resultados.")
        print(
            "PASS · 6 campanhas e comparação de energia ·",
            sum(x["count"] for x in result["campaigns"]),
            "simulações",
        )
