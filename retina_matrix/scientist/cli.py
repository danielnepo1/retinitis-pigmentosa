"""Comandos F1 independentes do ambiente numérico dos relatórios da v3."""

import argparse
import json
import os
from pathlib import Path

from .. import DATA, ROOT
from ..bench import MODELS
from . import (
    ProtocolSpec,
    audit_study,
    design_study,
    evaluate_study,
    list_studies,
    preregister,
    propose_next,
    run_study,
)
from .protocol import SCOPE, UNITS, parse, require

# Mesmo padrão da v2 sem importar os adaptadores biológicos da loja de campanhas.
HOME = Path(os.environ.get("RETINA_HOME", ROOT / "retina_campaigns/runtime")).resolve()


def main(argv):
    parser = argparse.ArgumentParser(
        prog="python3 -m retina_matrix scientist", description=SCOPE["notice"]
    )
    sub = parser.add_subparsers(required=True, dest="action")
    design = sub.add_parser("design", help="Gerar uma conjectura e um desenho editável em JSON")
    design.add_argument("id")
    design.add_argument("--seed", type=int, required=True)
    design.add_argument("--model", choices=MODELS)
    design.add_argument("--factor", choices=("chaperone", "glia", "stress"))
    design.add_argument("--time", type=float, default=2)
    design.add_argument("--intensity", type=float, default=0.6)
    design.add_argument("--margin", type=float, default=0.06)
    design.add_argument("--direction", choices=("increase", "decrease"))
    for name in ("preregister", "run", "evaluate", "propose", "list", "audit"):
        cmd = sub.add_parser(name)
        storage = cmd.add_mutually_exclusive_group()
        storage.add_argument("--home", type=Path, default=HOME, help="Mesma pasta de serve --home")
        if name in ("list", "audit", "propose"):
            storage.add_argument(
                "--published", action="store_true", help="Consultar a edição publicada"
            )
        if name == "preregister":
            cmd.add_argument("file", type=Path)
        elif name != "list":
            cmd.add_argument("id")
        if name == "evaluate":
            cmd.add_argument(
                "--explore", type=Path, help="JSON com nova hipótese e desfecho após a primária"
            )
        if name == "audit":
            cmd.add_argument("--expected", help="SHA-256 do pré-registro guardado pelo custodiante")

    a = parser.parse_args(argv)
    try:
        if a.action == "design":
            spec = design_study(
                a.id,
                seed=a.seed,
                model=a.model,
                factor=a.factor,
                intensity=a.intensity,
                time=a.time,
                margin=a.margin,
                direction=a.direction,
            )
            result = dict(**SCOPE, units=UNITS, protocol=spec.as_dict())
        else:
            root = DATA / "studies" if getattr(a, "published", False) else a.home / "scientist"
            if a.action == "preregister":
                obj = parse(a.file.read_bytes())
                if isinstance(obj, dict) and "protocol" in obj:
                    require(all(obj.get(k) == v for k, v in SCOPE.items()), "Escopo divergente.")
                    require(obj.get("units", UNITS) == UNITS, "Unidades divergentes.")
                    obj = obj["protocol"]
                result = preregister(root, ProtocolSpec(obj))
            elif a.action == "run":
                result = run_study(root, a.id)
            elif a.action == "evaluate":
                extra = parse(a.explore.read_bytes()) if a.explore else None
                require(not a.explore or isinstance(extra, dict), "Plano exploratório inválido.")
                result = evaluate_study(root, a.id, explore=extra)
            elif a.action == "propose":
                result = propose_next(root, a.id)
            elif a.action == "list":
                result = list_studies(root)
            elif a.action == "audit":
                result = audit_study(root, a.id, a.expected)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True))
    except (ValueError, OSError, TypeError, KeyError, ArithmeticError) as err:
        parser.error(str(err))
