"""Replay local sem rede. Nenhum comando atualiza os resultados esperados."""

import argparse
import json

from retina_lab import ROOT
from retina_lab.adapters import rho
from retina_lab.core.identity import digest, encode, hashes
from retina_matrix import release
from retina_matrix.validation import check

from . import DATA, design, empirical
from .registry import panel, registry


def inputs():
    return [*rho.FILES, "resultados/fase5_ext/rho/pares.csv",
            *["manifests/origins/" + name for name in
              ("medidas.json", "picos.csv", "desenho.json", "controle.json", "fontes.csv")]]


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(x) for x in value]
    return round(value, 10) if isinstance(value, float) else value


def run():
    expected = json.loads((DATA / "entradas.json").read_bytes())
    check(hashes(inputs()) == expected["sha256"], "Dados de entrada divergentes")
    code = hashes([p.relative_to(ROOT) for p in (ROOT / "retina_origins").glob("*.py")]
                  + ["retina_lab/adapters/rho.py", "retina_lab/core/identity.py"])
    empirical_results = empirical.analyze()
    synthetic = design.analyze()
    return rounded(dict(code=code, manifest=digest(encode(expected)), clinical_n=0,
                        F2=empirical_results, F1=synthetic, causal="INDETERMINADO",
                        F3="BLOCKED", F4="BLOCKED"))


def dump(value):
    return json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def verify():
    release.integrity()
    records = registry()
    check(dump(panel(records)).encode() == (DATA / "painel.json").read_bytes(), "Painel divergente")
    result = run()
    control = result["F1"]["bench"]
    check(control["audit"]["status"] == "PASS" and control["qc"] and control["manipulation_passed"]
          and control["primary"]["verdict"] == "REFUTADO", "Controle F1 divergente")
    check(dump(result).encode() == (DATA / "resultados.json").read_bytes(), "Replay divergente")
    return dict(status="PASS", questions=len(records["questions"]), edges=len(records["relations"]),
                campaigns=len(records["protocols"]), replay=control["audit"]["status"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("registry", "panel", "run", "verify"))
    action = parser.parse_args().command
    output = {"registry": registry, "panel": lambda: panel(registry()),
              "run": run, "verify": verify}[action]()
    print(dump(output), end="")


if __name__ == "__main__":
    main()
